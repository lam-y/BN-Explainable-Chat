# BN-Explainable-Chat
# Conversational AI Enabled Chatbot to Analyze Bayesian Networks Models

## 1. Project Overview
This project implements a hybrid explainable AI (XAI) web application for credit risk analysis and loan decision support. It combines a Hierarchical Bayesian Network built with `pgmpy` and a locally hosted `llama3.2` language model served through `Ollama`, connected via a `FastAPI` backend and a `React` / `TypeScript` frontend.

## 🎥 Demo
[Watch the BN Explainable Chat app Demo](https://drive.google.com/drive/folders/1FG08oZurrKhbVauP6GPzp5d66OgZcRuC?usp=drive_link)

The architecture decouples probabilistic inference from natural language explanation to preserve mathematical reliability and reduce hallucination. The Bayesian Network computes loan approval probabilities, evaluates intermediate risk pillars (*Financial Capacity* and *Credit Worthiness*), and flags borderline cases for human review, while the conversational module explains decisions and answers follow-up questions under strict prompt constraints and bilingual support (`en` / `ar`) via `Accept-Language`.

## 2. System Requirements
* **Runtime & Hardware:** A local machine capable of running `Python` and `Node.js`, with sufficient RAM for local inference and optional CPU/GPU configuration (`LOAN_CHAT_DEVICE=cpu` when running on CPU).
* **Local LLM Engine:** `Ollama` installed and running locally (default endpoint `http://localhost:11434`) with the `llama3.2` model pulled.
* **Backend Dependencies:** `Python`, `fastapi`, `uvicorn`, `pgmpy`, `pandas`, `numpy`, `scikit-learn`, `joblib`, `pydantic`, and `requests`.
* **Frontend Dependencies:** `Node.js` and `npm` for the `React` / `TypeScript` user interface.

## 3. Architecture & Flow Diagram
```mermaid
flowchart LR
    U["Loan Officer / User"] --> UI["Frontend UI (React / TypeScript)"]
    UI -->|"Evaluation & Chat Requests + Accept-Language"| API["FastAPI Backend"]
    API --> PREP["Input Validation, Discretization & Intermediate Pillars"]
    PREP --> BN["Hierarchical Bayesian Network (pgmpy - Variable Elimination)"]
    BN -->|"Decision, Probability & Factors"| API
    API -->|"Deterministic Summary / Contextual Prompt"| LLM["Local LLM (Ollama - llama3.2)"]
    LLM -->|"Response Cleaning & Complete-Sentence Truncation"| API
    API -->|"Display Decision, Explanation & Chat Reply"| UI
```

```
[User / Loan Officer]
        |
        v
[React / TypeScript UI] --(Request + Accept-Language)--> [FastAPI Backend]
                                                                |
                         +--------------------------------------+--------------------------------------+
                         |                                                                             |
                         v                                                                             v
         [Preprocessing & Intermediate Pillars]                                      [Prompt / Summary Builder]
                         |                                                                             |
                         v                                                                             |
         [Hierarchical Bayesian Network (pgmpy)]                                                       |
                         |                                                                             |
                         +--(Decision, Prob & Factors)--> [FastAPI Backend] <--(Cleaned Reply)-- [Local LLM (llama3.2)]
                                                                |
                                                                v
                                                    [React / TypeScript UI]
```

## 4. Dataset & Source
The model is built on a bank loan approval dataset (`Loan Approval Dataset`) containing 1,000 applicant records with financial and demographic attributes used to predict the loan outcome (`Loan`).

After preprocessing and hybrid feature selection, the system focuses on five primary attributes (*Credit Score*, *Annual Income*, *Existing Loans Count*, *Number of Dependents*, and *Employment Status*), applying training-set discretization (`pd.qcut`) and encoding to feed a three-tier hierarchical Bayesian structure through *Financial Capacity* and *Credit Worthiness* before reaching the final decision node.

* **Dataset Source:** [Loan Approval Dataset on Kaggle](https://www.kaggle.com/datasets/amineipad/loan-approval-dataset)

## 5. How to Run
### Step 1: Prepare Python Environment, Backend Dependencies, and Ollama

Create and activate your Python environment, navigate to the backend directory, and install the required Python packages from `requirements.txt`:

```bash
cd backend/bn_project
pip install -r requirements.txt
```

Next, make sure `Ollama` is running locally and pull the `llama3.2` model:

```bash
ollama pull llama3.2
ollama list
```

### Step 2: Start the FastAPI Backend
From the backend directory, start the API server with `uvicorn` (optionally setting `LOAN_CHAT_DEVICE=cpu` if you want to force CPU execution):

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### Step 3: Start the Frontend Application
From the frontend directory, install dependencies and run the development server:

```bash
npm install
npm run dev
```

### Step 4: Evaluate and Chat
Open the frontend URL in your browser, select your preferred language (`Accept-Language`), submit applicant loan details to view the Bayesian evaluation and initial explanation, and use the chat panel to ask follow-up questions about the decision or risk factors.
