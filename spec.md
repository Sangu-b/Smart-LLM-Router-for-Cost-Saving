# ---

**📄 Product Specification: "Smart-Switch" LLM Gateway (v1.0)**

## **1\. Project Goal**

Build an **OpenAI-compatible API Gateway** that dynamically routes incoming LLM prompts to different models based on complexity. The primary objective is to reduce operational costs by 60%+ without sacrificing response quality.

## ---

**2\. Functional Requirements**

### **2.1 Unified API Endpoint**

* **Protocol:** HTTP/REST  
* **Format:** Must mirror the OpenAI Chat Completions API (/v1/chat/completions).  
* **Drop-in Compatibility:** A developer should be able to change their base\_url to this gateway and have their app work perfectly.

### **2.2 Intelligent Routing (The Brain)**

* **Classifier:** Every incoming prompt must be analyzed by a "Micro-Model" (e.g., Phi-3) or a semantic router.  
* **Routing Logic:**  
  * **Tier 1 (Easy):** Greetings, formatting, simple summaries → Route to Llama-3-8B.  
  * **Tier 2 (Medium):** Data extraction, translation, moderate reasoning → Route to GPT-4o-mini.  
  * **Tier 3 (Hard):** Complex coding, legal analysis, math → Route to GPT-4o or Claude-3.5-Sonnet.

### **2.3 Observability & Logging**

* All requests must be logged to a **PostgreSQL** database.  
* **Tracked Data:** Prompt tokens, completion tokens, model used, and latency.  
* **Profit Tracking:** Calculate "Savings" for every request (  
  $$Cost\_{GPT4} \- Cost\_{Actual}$$  
  ).

## ---

**3\. Technical Implementation Plan**

### **3.1 Tech Stack**

* **Language:** Python 3.12+  
* **Framework:** FastAPI (Asynchronous)  
* **Orchestration:** LiteLLM (for multi-provider support)  
* **Database:** PostgreSQL with SQLAlchemy ORM

### **3.2 Data Schema (Core Table)**

SQL

CREATE TABLE request\_logs (  
    id SERIAL PRIMARY KEY,  
    timestamp TIMESTAMPTZ DEFAULT NOW(),  
    prompt\_text TEXT,  
    complexity\_score INT, \-- 1 to 3  
    selected\_model VARCHAR(50),  
    tokens\_in INT,  
    tokens\_out INT,  
    actual\_cost FLOAT,  
    savings\_vs\_premium FLOAT,  
    latency\_ms FLOAT  
);

## ---

**4\. Acceptance Criteria (Definition of Done)**

1. **Latency:** The routing decision must take less than **250ms**.  
2. **Cost Transparency:** A query to the DB should correctly return the total dollars saved for the day.  
3. **Failover:** If the "Tier 1" model is down, the system must automatically upgrade the request to "Tier 2" instead of failing.

