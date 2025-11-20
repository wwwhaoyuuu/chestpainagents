from state import WorkflowState
import random

def generate_symptoms(state: WorkflowState):
    # 找一些能生成患者数据的数据生成器来生成
    patient_case = {
        "name": "张三",
        "age": 58, 
        "sex": "男性",
        "symptom": "突发胸骨后压榨样疼痛",
        "radiation": "向左肩部放射",
        "associated_symptoms": "大汗淋漓, 濒死感",
        "address_village": "新乡二村",
        "address_detail": "幸福小区1号楼101",
    }
    
    log = state.get('log', [])
    log.append("[T+0min] 患者: (事件发生) 突发高危胸痛症状。")

    return {
        "simulation_time": 0,
        "patient_location": "AT_HOME",
        "patient_profile": patient_case,
        "log": log
    }