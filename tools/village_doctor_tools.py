from state import WorkflowState
from config_local import llm
import random

PROMISED_DRIVE_TIME_MINUTES = 5
def send_location_to_ambulance(state: WorkflowState):
    """
      乡医发送位置
    """
    time_elapsed = 1
    new_time = state['simulation_time'] + time_elapsed
    location = state['patient_profile'].get('address_village', 'unknow_address') + state['patient_profile'].get('address_detail', 'unknow_address')
    log = state['log']
    log.append(f"[T+{new_time}min] 乡医: 已将患者详细位置 '{location}' 发送给救护车。")
    
    return {
        "simulation_time": new_time,
        "log": log,
        "patient_exact_location": location
    }


def drive_to_patient_village(state: WorkflowState):
    """
      乡医 "5分钟内" 到达
    """
    time_elapsed = random.randint(3, 5) 
    new_time = state['simulation_time'] + time_elapsed
    
    log = state['log']
    log.append(f"[T+{new_time}min] 乡医: 已到达患者家中。(实际耗时 {time_elapsed} 分钟)")
    
    return {
        "simulation_time": new_time,
        "log": log
    }

def drive_to_patient_village(state: WorkflowState):
    """
    乡医赶到患者家中
    """    
    log = state.get('log', []).copy()
    current_time = state['simulation_time']
    
    dispatch_start_time = state.get('dispatch_time_village_doctor')
    promise_deadline = dispatch_start_time + PROMISED_DRIVE_TIME_MINUTES
    remaining_time = promise_deadline - current_time
    time_elapsed = random.randint(remaining_time, remaining_time + 1)
    if time_elapsed < 1: 
        time_elapsed = 1

    new_time = current_time + time_elapsed
    total_duration = new_time - dispatch_start_time
    log.append(f"[T+{new_time}min] 乡医: 已到达患者家中。(总耗时: {total_duration} 分钟)")
    return {"simulation_time": new_time, "log": log}

def perform_initial_assessment(state: WorkflowState):
    """
    乡医初步评估
    - 步骤 4: 评估意识、心率、呼吸、血压...
    - 职责: 1. 模拟评估耗时 2. (关键) LLM生成评估报告
    """
    time_elapsed = random.randint(5, 8)
    new_time = state['simulation_time'] + time_elapsed
    
    prompt = f"""
    你是一名经验丰富的乡医。
    你正在对一名 "{state['patient_profile']['symptom']}" 的患者进行初步评估。
    请根据你的职责 (初步评估, 急救措施, 病史询问)，生成一份简短的、包含"初步诊断"和"关键体征"的评估报告。
    (例如: "患者意识清楚... 血压150/90... 初步诊断: 疑似急性胸痛...")
    """
    assessment_report = llm.invoke(prompt).content
    log = state['log']
    log.append(f"[T+{new_time}min] 乡医: {assessment_report}")
    
    assessment_data = {
        "report": assessment_report,
        "vitals": {"BP": "150/90", "HR": 95}
    }

    return {
        "simulation_time": new_time,
        "log": log,
        "village_doctor_assessment": assessment_data,
        "vitals_data": assessment_data['vitals']
    }