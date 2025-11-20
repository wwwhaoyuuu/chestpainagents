from state import WorkflowState
from config_local import llm
from tools.dispatcher_tools import call_village_doctor_tool, call_ambulance_station_tool


# def dispatcher_agent(state: WorkflowState):
#     log = state.get('log', []).copy()
#     current_time = state.get('simulation_time', 0)

#     log.append(f"[T+{current_time}min] 120调度中心: 收到家属呼叫，开始处理...")
#     eta_promise = "5分钟内" 
#     prompt = f"""
#     你是一名专业的120急救调度员。你在 T+{current_time} 分钟时正在与家属通话，家属描述如下："{state['patient_description']}"
#     你的任务是：(重要) **只给**对预后无害、有益的建议 (例如: '保持镇静', '平躺')。(关键) 请在对话中，明确告诉家属："乡医会在 {eta_promise} 到达，请保持电话畅通。无需进行进一步询问。"
#     """
#     llm_response = llm.invoke(prompt).content
#     log.append(f"[T+{current_time}min] 120调度员: {llm_response}")
    
#     temp_state_for_tool1 = state.copy()
#     temp_state_for_tool1['log'] = log
#     tool_1_result = call_village_doctor_tool(temp_state_for_tool1)
#     dispatch_time_vd = tool_1_result["simulation_time"]
    
#     temp_state_for_tool2 = state.copy()
#     temp_state_for_tool2.update(tool_1_result)
#     tool_2_result = call_ambulance_station_tool(temp_state_for_tool2)
#     dispatch_time_amb = tool_2_result["simulation_time"]
    
#     return {
#         "simulation_time": tool_2_result["simulation_time"],
#         "log": tool_2_result["log"],
#         "dispatch_time_village_doctor": dispatch_time_vd, 
#         "dispatch_time_ambulance": dispatch_time_amb
#     }


def dispatcher_agent(state: WorkflowState):
    log = state.get('log', []).copy()
    current_time = state.get('simulation_time', 0)

    # --- 1. 定义约束 (Constraints) ---
    eta_promise = "5分钟内" # 这是你设定的、必须遵守的 "物理规律"
    profile = state['patient_profile']
    patient_desc = state['patient_description']
    address_village = profile.get('address_village', 'unkonw_village')
    address_detail = profile.get('address_detail', 'unknow_address')

    # --- 2. (新!) "智能" 调度员: 一次性生成所有对话 ---
    # 我们用一个 LLM 调用来完成调度员的所有 "思考"
    prompt = f"""
    你是一名专业的120急救调度员 (T+{current_time}min)。你刚接到了一个慌张的家属电话："{patient_desc}"

    你的任务是立即生成三段独立的对话，使用 '---' 作为分隔符：

    1.  **安抚家属**: (重要) 告诉家属乡医会 "{eta_promise}" 到达。给一些无害的建议 (如 "平躺")。
    2.  **指派乡医**: (目标: {address_village} {address_detail}) 明确告诉乡医必须在 {eta_promise} 到达，并要他发送位置给救护车。
    3.  **通知急救站**: (目标: {address_village}) 告诉救护车立即出车，乡医会发具体位置。

    请严格按照这个格式输出，用 '---' 分隔。
    """
    
    # LLM 生成所有台词
    llm_response_str = llm.invoke(prompt).content
    
    # 解析 LLM 的输出
    try:
        parts = llm_response_str.split('---')
        comfort_msg = parts[0].strip()
        vd_dispatch_msg = parts[1].strip()
        amb_dispatch_msg = parts[2].strip()
    except Exception as e:
        print(f"--- (警告) LLM 未能正确生成三分隔对话，使用备用方案 ---")
        # 如果 LLM 格式化失败，使用备用（Fallback）的硬编码
        comfort_msg = f"您好，请保持镇静，乡医会在 {eta_promise} 到达，请保持电话畅通。"
        vd_dispatch_msg = f"你村 {address_detail} 住户发生胸痛，请在 {eta_promise} 到达，并请将患者家庭位置发给急救医生。"
        amb_dispatch_msg = f"{address_village} 有胸痛患者，请立即出车。乡医会把具体位置发给你们。"

    # --- 3. 执行 & 记录 (安抚家属) ---
    log.append(f"[T+{current_time}min] 120调度中心: 收到家属呼叫，开始处理...")
    log.append(f"[T+{current_time}min] 120调度员: {comfort_msg}")
    
    # --- 4. 执行 & 记录 (呼叫乡医) ---
    temp_state_for_tool1 = state.copy()
    temp_state_for_tool1['log'] = log
    # (新) 将 LLM 生成的消息作为参数传递
    tool_1_result = call_village_doctor_tool(temp_state_for_tool1, message=vd_dispatch_msg)
    dispatch_time_vd = tool_1_result["simulation_time"]
    
    # --- 5. 执行 & 记录 (呼叫救护车) ---
    temp_state_for_tool2 = state.copy()
    temp_state_for_tool2.update(tool_1_result) # 传递最新的 log 和 time
    # (新) 将 LLM 生成的消息作为参数传递
    tool_2_result = call_ambulance_station_tool(temp_state_for_tool2, message=amb_dispatch_msg)
    dispatch_time_amb = tool_2_result["simulation_time"]
    
    return {
        "simulation_time": tool_2_result["simulation_time"],
        "log": tool_2_result["log"],
        "dispatch_time_village_doctor": dispatch_time_vd, 
        "dispatch_time_ambulance": dispatch_time_amb
    }