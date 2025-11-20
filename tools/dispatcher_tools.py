from state import WorkflowState
import random
from config_local import llm


# def call_village_doctor_tool(state: WorkflowState):
#     """
#     (呼叫 & 应答) 乡医
#     """
#     # 模拟打电话的耗时，假设电话1分钟
#     log = state.get('log', []).copy()
#     current_time = state.get('simulation_time', 0)
    
#     time_elapsed = 1
#     new_time = current_time + time_elapsed
    
#     address_village = state['patient_profile'].get('address_village', 'unkonw_village')
#     address_detail = state['patient_profile'].get('address_detail', 'unknow_address')

#     log.append(f"[T+{new_time}min] 120调度中心: (系统动作) 电话通知 {address_village} 的乡医。")
#     log.append(f"[T+{new_time}min] 120调度中心: '你村 {address_detail} 住户发生胸痛，请在5分钟内到达，并请将患者家庭位置发给急救医生。'")
#     log.append(f"[T+{new_time}min] 乡医: 收到，我现在出发去该住户家。")
    
#     return {
#         "simulation_time": new_time,
#         "log": log
#     }


# def call_ambulance_station_tool(state: WorkflowState):
#     """
#     (呼叫 & 应答) 急救站
#     """
#     log = state.get('log', []).copy()
#     current_time = state.get('simulation_time', 0)
#     # 1. 模拟打电话的耗时
#     time_elapsed = 1
#     new_time = current_time + time_elapsed
#     village = state['patient_profile'].get('address_village', 'unkonw_village')
    
#     log.append(f"[T+{new_time}min] 120调度中心: (系统动作) 电话通知医院急救站。")
#     log.append(f"[T+{new_time}min] 120调度中心: '{village} 有胸痛患者，请立即出车。乡医会把具体位置发给你们。'")
#     log.append(f"[T+{new_time}min] 救护车: 收到，我们立刻出发。")
    
#     return {
#         "simulation_time": new_time,
#         "log": log
#     }


def call_village_doctor_tool(state: WorkflowState, message: str):
    """
    (已修正) "哑巴"工具：
    1. 接收一个 'message' 参数。
    2. 记录这个 'message'。
    3. 调用 LLM "扮演" 乡医来获取回复。
    """
    log = state.get('log', []).copy()
    current_time = state.get('simulation_time', 0)
    
    # 模拟打电话的耗时
    time_elapsed = 1
    new_time = current_time + time_elapsed
    
    # 1. (新) 记录从 "智能体" 传入的调度消息
    log.append(f"[T+{new_time}min] 120调度中心: (系统动作) 电话通知乡医。")
    log.append(f"[T+{new_time}min] 120调度中心: '{message}'") # <--- 使用传入的消息
    
    # 2. (新) "即兴" 生成乡医的回复
    prompt = f"""
    你是一名乡医，刚接到120电话："{message}"
    请用非常简短、专业的方式回复 (例如: "收到，马上出发。")。
    """
    village_doctor_response = llm.invoke(prompt).content
    log.append(f"[T+{new_time}min] 乡医: {village_doctor_response}")
    
    return {
        "simulation_time": new_time,
        "log": log
    }


def call_ambulance_station_tool(state: WorkflowState, message: str):
    """
    (已修正) "哑巴"工具：
    1. 接收一个 'message' 参数。
    2. 记录这个 'message'。
    3. 调用 LLM "扮演" 救护车来获取回复。
    """
    log = state.get('log', []).copy()
    current_time = state.get('simulation_time', 0)
    # 1. 模拟打电话的耗时
    time_elapsed = 1
    new_time = current_time + time_elapsed
    
    # 1. (新) 记录从 "智能体" 传入的调度消息
    log.append(f"[T+{new_time}min] 120调度中心: (系统动作) 电话通知医院急救站。")
    log.append(f"[T+{new_time}min] 120调度中心: '{message}'") # <--- 使用传入的消息
    
    # 2. (新) "即兴" 生成救护车的回复
    prompt = f"""
    你是医院急救站救护车的值班员，刚接到120电话："{message}"
    请用非常简短、专业的方式回复 (例如: "收到，立即出车。")。
    """
    ambulance_response = llm.invoke(prompt).content
    log.append(f"[T+{new_time}min] 救护车: {ambulance_response}")
    
    return {
        "simulation_time": new_time,
        "log": log
    }