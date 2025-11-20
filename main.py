from config_local import llm
from workflow import create_workflow
from state import WorkflowState
import uuid

def run_simulation():
    app = create_workflow()
    initial_state: WorkflowState = {
        "simulation_time": 0,
        "patient_location": "",
        "patient_profile": {},
        "patient_description": "",
        "patient_exact_location": "",
        "village_doctor_assessment": {},
        "vitals_data": {},
        "ecg_image_b64": None, 
        "blood_troponin_results": "",
        "family_consent": "", 
        "diagnosis": "未诊断",
        "log": [], 
        "metrics": {}
    }
    
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    final_state = {}
    
    try:
        for event in app.stream(initial_state, config=config):
            for key, value in event.items():
                print(f"\n--- [流程进入节点: {key}] ---")
                final_state = value 
    except Exception as e:
        print(f"仿真运行时出错: {e}")
        return

    # print("\n--- 仿真结束 ---")
    # print(f"总仿真时间: {final_state.get('simulation_time', 'N/A')} 分钟")
    
    # print("\n--- 最终病历 (Final State) ---")
    # print(f"家属描述: {final_state.get('patient_description', 'N/A')}")
    
    if 'log' in final_state:
        for line in final_state['log']:
            print(line)

if __name__ == "__main__":
    run_simulation()
