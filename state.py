from typing import TypedDict, List, Dict, Any, Union, Annotated

def merge_simulation_time(
    a: int, 
    b: int
) -> int:
    """返回两个并行分支中的最大时间"""
    return max(a, b)

def merge_logs(
    a: list, 
    b: list
) -> list:
    """拼接两个并行分支的日志列表"""
    return a + b

def merge_patient_location(
    a: str,
    b: str
) -> str:
    """
    合并 'patient_location'。
    确保 "更高级" 的状态 (IN_AMBULANCE) 覆盖 "旧" 状态 (AT_HOME)。
    """
    # 优先级: IN_HOSPITAL > IN_AMBULANCE > AT_HOME
    if a == "IN_HOSPITAL" or b == "IN_HOSPITAL":
        return "IN_HOSPITAL"
    if a == "IN_AMBULANCE" or b == "IN_AMBULANCE":
        return "IN_AMBULANCE"
    if a == "AT_HOME" or b == "AT_HOME":
        return "AT_HOME"
    return "" # 默认/初始状态

def merge_metrics(a: dict, b: dict) -> dict:
    """合并 metrics 字典"""
    return {**a, **b}


class WorkflowState(TypedDict):
    # 合并 time
    simulation_time: Annotated[int, merge_simulation_time]
    
    # 合并 location
    patient_location: Annotated[str, merge_patient_location]
    
    # --- 参与者/数据流 ---
    patient_profile: Dict[str, Any]
    patient_description: str
    patient_exact_location: str
    village_doctor_assessment: Dict[str, Any]
    
    # 握手时间戳
    dispatch_time_village_doctor: int # 120 呼叫乡医的 "挂电话" 时间
    dispatch_time_ambulance: int # 120 呼叫救护车的 "挂电话" 时间
    
    # --- 医疗数据 ---
    vitals_data: Dict[str, Any]
    ecg_image_b64: Union[str, None]
    blood_troponin_results: str
    family_consent: str
    diagnosis: str
    
    # 合并 log
    log: Annotated[list, merge_logs]
    metrics: Dict[str, Any]

