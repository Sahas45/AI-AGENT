from crew_setup import (
    get_technical_agent,
    get_conceptual_agent,
    get_problem_agent,
    get_hr_agent,
    run_agent_ask,
    run_agent_evaluate
)

AGENTS = [
    ("Technical Interviewer", get_technical_agent),
    ("Conceptual Interviewer", get_conceptual_agent),
    ("Problem-Solving Interviewer", get_problem_agent),
    ("HR Interviewer", get_hr_agent),
]

def start_interview(branch, role):
    session = {
        "branch": branch,
        "role": role,
        "history": [],
        "current_agent_index": 0
    }

    # Pick first agent
    _, agent_fn = AGENTS[0]
    agent = agent_fn()

    # Ask first question
    first_q = run_agent_ask(agent, branch, role, session["history"])
    session["history"].append({
        "agent": AGENTS[0][0],
        "question": first_q,
        "answer": None,
        "feedback": None
    })

    return {"session": session, "question": first_q}


def next_question(session, answer):
    idx = session["current_agent_index"]
    agent_name, agent_fn = AGENTS[idx]
    agent = agent_fn()

    # Save answer
    session["history"][-1]["answer"] = answer

    # Evaluate
    feedback, follow_up = run_agent_evaluate(agent, session["history"][-1]["question"], answer)
    session["history"][-1]["feedback"] = feedback

    # If follow-up: same agent asks again
    if follow_up:
        next_q = follow_up
        session["history"].append({
            "agent": agent_name,
            "question": next_q,
            "answer": None,
            "feedback": None
        })
        return {
            "next_question": next_q,
            "feedback": feedback,
            "session": session
        }

    # Move to next agent if available
    if idx + 1 < len(AGENTS):
        session["current_agent_index"] += 1
        agent_name, agent_fn = AGENTS[session["current_agent_index"]]
        agent = agent_fn()

        next_q = run_agent_ask(agent, session["branch"], session["role"], session["history"])

        session["history"].append({
            "agent": agent_name,
            "question": next_q,
            "answer": None,
            "feedback": None
        })

        return {
            "next_question": next_q,
            "feedback": feedback,
            "session": session
        }

    # Interview complete
    return {
        "next_question": "",
        "feedback": feedback,
        "session": session
    }
