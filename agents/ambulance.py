# /agents/ambulance.py
from state import WorkflowState
from config_local import llm
from tools.ambulance_tools import (
    drive_to_patient_ambulance,
    perform_ecg_and_vitals_ambulance,
    transmit_ecg_to_cardiologist,
    draw_blood_samples,
    administer_medication_ambulance,
    load_patient_to_ambulance
)
from tools.family_tools import get_family_consent


def ambulance_drive_agent(state: WorkflowState):
    return drive_to_patient_ambulance(state)


# --- (新) 智能体 1: 救护车 (现场) ---
def ambulance_on_site_agent(state: WorkflowState):
    """
    急救车 (现场治疗 @ AT_HOME)
    - (粉色区域): 1. (ECG/评估) 2. (用药) 3. (上传ECG)
    """
    temp_state = state.copy()
    
    # 1. (执行) 采集心电图/评估 (步骤 5.1, 5.2)
    ecg_result = perform_ecg_and_vitals_ambulance(temp_state)
    temp_state.update(ecg_result)
    
    # 2. (执行) 确诊后用药 (步骤 5.3)
    med_result = administer_medication_ambulance(temp_state)
    temp_state.update(med_result)

    # 3. (执行) 发送心电图 (步骤 5.4)
    transmit_result = transmit_ecg_to_cardiologist(temp_state)
    temp_state.update(transmit_result)
    
    return {
        "simulation_time": temp_state["simulation_time"],
        "log": temp_state["log"],
        "ecg_image_b64": temp_state["ecg_image_b64"],
        "diagnosis": temp_state["diagnosis"],
        "vitals_data": temp_state["vitals_data"],
    }

# --- (新) 智能体 2: 救护车 (途中) ---
def ambulance_en_route_agent(state: WorkflowState):
    """
    急救车 (转运途中 @ IN_AMBULANCE)
    - (黄色区域): 4. (采血) 5. (预谈话) 6. (获取同意) 7. (通知心内科)
    """
    temp_state = state.copy()
    
    # 4. (执行) 采血 (步骤 6)
    blood_result = draw_blood_samples(temp_state)
    temp_state.update(blood_result)
    
    # 5. (决策) 预谈话 (步骤 6)
    current_time_for_prompt = temp_state['simulation_time']
    
    # 你是一名急救医生 (T+{current_time_for_prompt}min)。
    # 你已确诊患者为 "{temp_state['diagnosis']}"。
    # 心肌三项结果为 "{temp_state['blood_troponin_results']}"。
    
    # 你的任务是：
    # 与家属"预谈话"，解释病情，并提出治疗建议 (溶栓 or 介入手术)。
    
    prompt = f"""
    你是一名急救医生，你已诊断了一位患者为 "{temp_state['diagnosis']}"，心肌三项结果为 "{temp_state['blood_troponin_results']}"。
    你的任务是：快速简单给家属解释病情，并提出治疗建议供家属选择和同意 (溶栓 or 介入手术)。
    """
    llm_response = llm.invoke(prompt).content
    temp_state['log'].append(f"[T+{current_time_for_prompt}min] 急救医生 (预谈话): {llm_response}")

    # 6. (执行) 获取同意 (步骤 6)
    consent_result = get_family_consent(temp_state, "介入手术")
    temp_state.update(consent_result)
    
    # 7. (日志) 通知心内科 (步骤 6)
    current_time_final = temp_state['simulation_time']
    temp_state['log'].append(f"[T+{current_time_final}min] 急救医生: (系统动作) 家属同意介入！已通知心内科医生启动导管室！")
    
    return {
        "simulation_time": temp_state["simulation_time"],
        "log": temp_state["log"],
        "blood_troponin_results": temp_state["blood_troponin_results"],
        "family_consent": temp_state["family_consent"]
    }

# def ambulance_treat_and_pretalk_agent(state: WorkflowState):
#     """
#     急救车 (治疗与预谈话)
#     """
#     temp_state = state.copy()

#     ecg_result = perform_ecg_and_vitals_ambulance(temp_state)
#     temp_state.update(ecg_result)
    
#     med_result = administer_medication_ambulance(temp_state)
#     temp_state.update(med_result)

#     transmit_result = transmit_ecg_to_cardiologist(temp_state)
#     temp_state.update(transmit_result)

#     blood_result = draw_blood_samples(temp_state)
#     temp_state.update(blood_result)
    
#     current_time_for_prompt = temp_state['simulation_time']
#     prompt = f"""
#     你是一名急救医生，你已诊断了一位患者为 "{temp_state['diagnosis']}"，心肌三项结果为 "{temp_state['blood_troponin_results']}"。
#     你的任务是：只需要快速简单给家属解释病情，并提出治疗建议 (溶栓 or 介入手术)。
#     """
#     llm_response = llm.invoke(prompt).content
#     temp_state['log'].append(f"[T+{current_time_for_prompt}min] 急救医生: {llm_response}")

#     consent_result = get_family_consent(temp_state, "介入手术")
#     temp_state.update(consent_result)
    
#     current_time_final = temp_state['simulation_time']
#     temp_state['log'].append(f"[T+{current_time_final}min] 急救医生: 家属同意介入！已通知心内科医生启动导管室！")
    
#     return {
#         "simulation_time": temp_state["simulation_time"],
#         "log": temp_state["log"],
#         "ecg_image_b64": temp_state["ecg_image_b64"],
#         "diagnosis": temp_state["diagnosis"],
#         "vitals_data": temp_state["vitals_data"],
#         "blood_troponin_results": temp_state["blood_troponin_results"],
#         "family_consent": temp_state["family_consent"]
#     }
    
