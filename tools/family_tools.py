from state import WorkflowState
from config_local import llm
import random

def make_120_call(state: WorkflowState):
    log = state.get('log', []).copy()
    current_time = state.get('simulation_time', 0)
    
    time_elapsed = random.randint(2, 5) 
    new_time = current_time + time_elapsed
    
    profile = state['patient_profile']
    
    prompt = f"""
    你是一个普通人，你的家人（姓名{profile['name']}{profile['age']}岁{profile['sex']}）刚刚突然"{profile['symptom']}" 还 "{profile['associated_symptoms']}"。你非常慌乱，正在拨打120，请生成你对120调度员说的第一句话。
    要求：必须包含你的姓名（请假定你和患者的关系，并根据关系和中国姓氏规则，例如子女一般随父姓，生成一个简单的名字）、患者的姓名和地点（{profile['address_village']}+{profile['address_detail']}），并且回答要口语化、非专业化（例如只知道前胸这种位置，而不知道胸骨）、慌乱，只能回答中文。
    """
    
    description = llm.invoke(prompt).content
    
    log.append(f"[T+{new_time}min] 家属: '{description}'")

    return {
        "simulation_time": new_time,
        "log": log,
        "patient_description": description
    }
    
def get_family_consent(state: WorkflowState, proposed_treatment: str):
    log = state.get('log', []).copy()
    current_time = state.get('simulation_time', 0)
    
    time_elapsed = 2
    new_time = current_time + time_elapsed
    
    consent_given = f"同意 {proposed_treatment}"
    log.append(f"[T+{new_time}min] 家属: 我们同意！{consent_given}！")
    
    return {
        "simulation_time": new_time,
        "log": log,
        "family_consent": consent_given
    }