from session_store import SessionPhase, SessionState, get_session, update_session
from agents import teaching_agent, interaction_agent, assessment_agent

class Orchestrator:
    def __init__(self):
        self.MAX_INTERACTIONS = 3
        self.MAX_ASSESSMENT_QUESTIONS = 3

    def start_class(self, session: SessionState):
        # 1. Generate Teaching Content
        teaching_json_str = teaching_agent.get_teaching_content()
        
        # Try to parse it to ensure it's valid, otherwise fallback
        import json
        try:
            lesson_data = json.loads(teaching_json_str)
        except:
            # Fallback if LLM fails to generate JSON
            lesson_data = {
                "lesson_title": "Fractions",
                "timeline": [
                    {"id": 1, "narration": teaching_json_str, "duration_sec": 5, "visual": {"type": "text_overlay", "text": "Welcome"}}
                ]
            }

        # 2. Update State
        session.phase = SessionPhase.TEACHING
        # Store the lesson data in history (or a new 'context' field if we had one)
        session.history.append({"role": "teacher", "content": "Started Video Lesson"})
        update_session(session)
        
        return {
            "session_id": session.session_id,
            "phase": session.phase,
            "lesson": lesson_data, # Send Structured Data
            "message": "Starting Video Lesson..." # Fallback text
        }

    def process_answer(self, session_id: str, human_answer: str):
        session = get_session(session_id)
        if not session:
            return {"error": "Session not found"}

        current_phase = session.phase
        response_data = {}

        # LOGIC: Transition from TEACHING to INTERACTION
        if current_phase == SessionPhase.TEACHING:
            # User acknowledged teaching. Switch to Interaction.
            session.phase = SessionPhase.INTERACTION
            session.interaction_count = 0
            
            # Start interaction
            msg = "Great! Let's try some practice. What is a fraction?" # Initial prompt
            # Or ask the agent to start
            # For simplicity, we'll treat their input as the first interaction trigger
            
            ai_response = interaction_agent.get_interaction_response(human_answer)
            session.interaction_count += 1
            
            response_data = {
                "phase": SessionPhase.INTERACTION,
                "message": ai_response,
                "speakable_text": ai_response
            }

        # LOGIC: INTERACTION Loop
        elif current_phase == SessionPhase.INTERACTION:
            # Get response from Interaction Agent
            ai_response = interaction_agent.get_interaction_response(human_answer)
            session.interaction_count += 1
            
            # Check if we should move to Assessment
            if session.interaction_count >= self.MAX_INTERACTIONS:
                session.phase = SessionPhase.ASSESSMENT
                # Generate first question
                first_q = assessment_agent.generate_question()
                # We need to store this question to evaluate the NEXT answer
                session.history.append({"metadata": "current_question", "content": first_q})
                
                response_data = {
                    "phase": SessionPhase.ASSESSMENT,
                    "message": f"{ai_response} Now, let's take a quick quiz! Question 1: {first_q}",
                    "next_question": first_q,
                    "speakable_text": "Time for a quiz."
                }
            else:
                response_data = {
                    "phase": SessionPhase.INTERACTION,
                    "message": ai_response,
                    "speakable_text": ai_response
                }

        # LOGIC: ASSESSMENT Loop
        elif current_phase == SessionPhase.ASSESSMENT:
            # 1. Evaluate previous answer
            # Retrieve last question from history logic (simplified)
            last_q_entry = next((item for item in reversed(session.history) if item.get("metadata") == "current_question"), None)
            last_q = last_q_entry["content"] if last_q_entry else "Unknown Question"
            
            eval_result = assessment_agent.evaluate_answer(last_q, human_answer)
            session.assessment_score += eval_result["score"]
            
            # Check if quiz is done (let's say we check how many questions we've asked)
            questions_asked = sum(1 for item in session.history if item.get("metadata") == "current_question")
            
            if questions_asked >= self.MAX_ASSESSMENT_QUESTIONS:
                session.phase = SessionPhase.END
                final_msg = f"Quiz complete! {eval_result['feedback']} Your final score is {session.assessment_score}/{self.MAX_ASSESSMENT_QUESTIONS}. Great work today!"
                response_data = {
                    "phase": SessionPhase.END,
                    "message": final_msg,
                    "score": session.assessment_score,
                    "feedback": final_msg,
                    "speakable_text": "Quiz complete. Great job."
                }
            else:
                # Next Question
                next_q = assessment_agent.generate_question()
                session.history.append({"metadata": "current_question", "content": next_q})
                
                response_data = {
                    "phase": SessionPhase.ASSESSMENT,
                    "message": f"{eval_result['feedback']} Next Question: {next_q}",
                    "next_question": next_q,
                    "speakable_text": "Next question."
                }

        elif current_phase == SessionPhase.END:
             response_data = {
                "phase": SessionPhase.END,
                "message": "Class is over. Refresh to start again.",
                "speakable_text": "Class dismissed."
            }

        # Save state
        session.history.append({"role": "user", "content": human_answer})
        session.history.append({"role": "ai", "content": response_data.get("message", "")})
        update_session(session)
        
        return response_data
