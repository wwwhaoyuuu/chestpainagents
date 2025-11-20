from state import WorkflowState
from tools.village_doctor_tools import drive_to_patient_village, send_location_to_ambulance, perform_initial_assessment

def village_doctor_agent(state: WorkflowState):    
    temp_state = state.copy()
    location_result = send_location_to_ambulance(temp_state)
    temp_state.update(location_result)
    drive_result = drive_to_patient_village(temp_state)
    temp_state.update(drive_result)
    assessment_result = perform_initial_assessment(temp_state)
    
    return {
        "simulation_time": assessment_result["simulation_time"],
        "log": assessment_result["log"],
        "village_doctor_assessment": assessment_result["village_doctor_assessment"],
        "vitals_data": assessment_result["vitals_data"],
        "patient_exact_location": location_result["patient_exact_location"]
    }
    