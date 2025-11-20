from state import WorkflowState
import random

def prepare_surgery_room(state: WorkflowState):
    """导管室准备手术"""
    # 模拟准备时间 (这个时间与救护车转运并行)
    time_elapsed = random.randint(10, 15)
    new_time = state['simulation_time'] + time_elapsed
    log = state['log']
    log.append(f"[T+{new_time}min] 导管室团队: 手术室、设备、人员准备就绪。")
    return {"simulation_time": new_time, "log": log}

def perform_pci(state: WorkflowState):
    """(V5.7) 工具 12: (导丝通过) D2W"""
    print("--- V5.7 工具: perform_pci ---")
    
    # 模拟患者交接、上台、穿刺、导丝通过的时间
    time_elapsed = random.randint(10, 20)
    new_time = state['simulation_time'] + time_elapsed
    
    log = state['log']
    log.append(f"[T+{new_time}min] 导管室团队: (D2W) 导丝通过！手术开始。")
    
    metrics = state.get('metrics', {})
    metrics['d2w_time'] = new_time
    # (关键) 计算 D2B (激活到导丝)
    if 'd2b_timer_activated_time' in metrics:
        d2b_minutes = new_time - metrics['d2b_timer_activated_time']
        metrics['D2B_minutes'] = d2b_minutes
        log.append(f"[T+{new_time}min] (指标) D2B (激活-导丝) 时间: {d2b_minutes} 分钟。")
    
    return {"simulation_time": new_time, "log": log, "metrics": metrics}