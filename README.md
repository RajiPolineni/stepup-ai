# StepUp AI - Grade 5 Fractions Class (MVP)

A confidence-first agentic AI system that teaches Grade 5 Fractions using a controlled 4-agent architecture.

## 🏗 Architecture

The system uses a strict **Orchestrator-Worker** pattern. Agents do NOT talk to each other.

### 1️⃣ Orchestrator Agent
- **Role**: Class conductor.
- **Responsibility**: Manages the flow `START → TEACHING → INTERACTION → ASSESSMENT → END`.
- **Logic**: Enforces business rules (e.g., "Must have 3 interactions before assessment").

### 2️⃣ Teaching Agent
- **Role**: The Friendly Teacher.
- **Phase**: `TEACHING`
- **Responsibility**: Explains concepts in simple, spoken English. No evaluation.

### 3️⃣ Interaction Agent
- **Role**: The Facilitator.
- **Phase**: `INTERACTION`
- **Responsibility**: Asks checking questions, normalizes answers, offers encouragement. No judgment.

### 4️⃣ Assessment Agent
- **Role**: The Examiner.
- **Phase**: `ASSESSMENT`
- **Responsibility**: Generates quiz questions, evaluates correctness, scores performance.

## 🚀 Setup & Run

### Prerequisites
- Python 3.8+
- OpenAI API Key

### Installation

1. **Clone/Navigate** to the project folder:
   ```bash
   cd stepup_ai
   ```

2. **Install Dependencies**:
   ```bash
   pip install fastapi uvicorn openai python-dotenv
   ```

3. **Configure Environment**:
   Create a `.env` file in `backend/`:
   ```env
   OPENAI_API_KEY=your_key_here
   ```

4. **Run Backend**:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

5. **Run Frontend**:
   Simply open `frontend/index.html` in your browser.

## 🧪 Testing the Flow

1. Click **Start Class**.
2. **Teaching Phase**: Read/Listen to the explanation of fractions.
3. **Interaction Phase**: The AI will ask you simple questions. Type any answer.
4. **Assessment Phase**: After a few interactions, take the short quiz.
5. **End**: See your final feedback.

## 🔮 Future Extension (MCP)

This architecture is designed for Model Context Protocol (MCP):
- Agents can be refactored into standalone MCP servers.
- The Orchestrator can be upgraded to an MCP Host.
