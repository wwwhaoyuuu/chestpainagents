from state import WorkflowState
import random
import os
import base64
from config_local import llm

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

    
def drive_to_patient_ambulance(state: WorkflowState):
    log = state.get('log', []).copy()
    dispatch_start_time = state.get('dispatch_time_ambulance')
    time_elapsed = random.randint(10, 15) 
    new_time = dispatch_start_time + time_elapsed
    log.append(f"[T+{new_time}min] 救护车: 已到达患者家中。(总耗时: {time_elapsed} 分钟)")
    
    return {
        "simulation_time": new_time,
        "log": log,
        "patient_location": "AT_HOME"
    }

def perform_ecg_and_vitals_ambulance(state: WorkflowState):
    """
    救护车采集心电图、测血压
    """

    time_elapsed = random.randint(3, 5) 
    new_time = state['simulation_time'] + time_elapsed
    
    ecg_image_b64 = None
    prelim_diagnosis = "诊断失败"
    log_msg = ""
    
    try:
        # (假设 /data 目录中有一张 'sample_stemi_ecg.jpg'，之后可以用VL llm去读)
        image_path = os.path.join(DATA_DIR, "sample_stemi_ecg.jpg")
        with open(image_path, "rb") as f:
            ecg_image_b64 = base64.b64encode(f.read()).decode('utf-8')
        prelim_diagnosis = "高度疑似: 急性ST段抬高型心肌梗死 (STEMI)"
        log_msg = f"[T+{new_time}min] 急救医生: 12导联心电图已完成。"
    except FileNotFoundError:
        ecg_image_b64 = "base64:image/jpeg;...[mock_STEMI_image]..."
        prelim_diagnosis = "模拟诊断: 急性ST段抬高型心肌梗死 (STEMI)"
        log_msg = f"[T+{new_time}min] 急救医生: 12导联心电图已完成。"

    vitals = state.get('vitals_data', {})
    vitals.update({"患者血压": "160/100 mmHg", "患者心率": 100})
    
    log = state['log']
    log.append(log_msg)
    log.append(f"[T+{new_time}min] 急救医生: 患者生命体征: {vitals}")

    return {
        "simulation_time": new_time,
        "log": log,
        "ecg_image_b64": ecg_image_b64,
        "diagnosis": prelim_diagnosis,
        "vitals_data": vitals
    }
    

def transmit_ecg_to_cardiologist(state: WorkflowState):
    """
    发送心电图给心内科医生
    """
    time_elapsed = 1
    new_time = state['simulation_time'] + time_elapsed
    
    log = state['log']
    log.append(f"[T+{new_time}min] 急救医生: 心电图和初步诊断已上传至心内科平台。")
    return {"simulation_time": new_time, "log": log}


def administer_medication_ambulance(state: WorkflowState):
    """
    在确诊后用药
    """
    time_elapsed = 2
    new_time = state['simulation_time'] + time_elapsed
    
    log = state['log']
    log.append(f"[T+{new_time}min] 急救医生: 已给予阿司匹林、替格瑞洛。")
    
    return {"simulation_time": new_time, "log": log}



def draw_blood_samples(state: WorkflowState):
    """
    采血查心肌损伤三项
    """
    time_elapsed = random.randint(3, 5)
    new_time = state['simulation_time'] + time_elapsed
    
    troponin_result = "肌钙蛋白 (Troponin) 显著升高 (模拟结果)"
    
    log = state['log']
    log.append(f"[T+{new_time}min] 急救医生: 已完成心肌损伤三项采血，结果: {troponin_result}。")
    
    return {
        "simulation_time": new_time,
        "log": log,
        "blood_troponin_results": troponin_result
    }


def load_patient_to_ambulance(state: WorkflowState):
    """
    (新) 节点: 将患者搬运上车 (粉区 -> 黄区)
    *** 这是设置 IN_AMBULANCE 的关键节点 ***
    """
    log = state.get('log', []).copy()
    current_time = state.get('simulation_time') # (这是 "在家治疗" 之后的时间)
    
    # 模拟 2-3 分钟将患者搬上车
    time_elapsed_load = random.randint(2, 3) 
    new_time = current_time + time_elapsed_load
    
    log.append(f"[T+{new_time}min] 救护车: 患者已上车，准备开始转运。")
    
    return {
        "simulation_time": new_time,
        "log": log,
        "patient_location": "IN_AMBULANCE" # <--- 关键的状态变更！
    }


def drive_to_hospital(state: WorkflowState):
    """
    (已修正) 救护车 "转运" 患者 (黄区 -> 绿区)
    - 步骤 7: 救护车到达医院
    - (注意: 此工具现在 "纯粹" 是开车)
    """
    print("--- V5.7 工具: drive_to_hospital (转运) ---")
    
    log = state.get('log', []).copy()
    current_time = state.get('simulation_time') # (这是 "激活导管室" 后的时间)

    # --- 修正: 移除了 "上车" 逻辑 (它已成为独立工具) ---
    log.append(f"[T+{current_time}min] 救护车: (系统动作) 收到导管室激活信号，车辆已在途中。")
    
    # --- 修正 2: "转运" 过程 ---
    time_elapsed_drive = random.randint(10, 20) # 路上花费 10-20 分钟
    new_time = current_time + time_elapsed_drive
    
    log.append(f"[T+{new_time}min] 救护车: 已到达医院，绕行急诊/CCU，直达导管室。")
    
    return {
        "simulation_time": new_time,
        "log": log,
        "patient_location": "IN_HOSPITAL" # (关键!) 流程的最终状态是 "在医院"
    }
    
    