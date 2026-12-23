\# Vodafone Business Assistant



An AI-powered chatbot prototype designed to help users understand and navigate a business platform through natural-language questions.



\## Project Overview



The Vodafone Business Assistant provides information about platform sections, available functionality, and documented business workflows.



It combines a structured JSON knowledge base, keyword-based retrieval, predefined responses, and a locally hosted large language model to generate relevant answers.



\## Technologies Used



\*\*Frontend\*\*

\- React

\- Vite

\- CSS



\*\*Backend\*\*

\- Python

\- Flask

\- Flask-CORS

\- Requests



\*\*AI and Knowledge Retrieval\*\*

\- Ollama

\- Qwen 2.5:7B

\- JSON-based knowledge base

\- Python keyword-based retrieval



\## System Architecture



1\. The user submits a question through the React interface.

2\. React sends the question to the Flask backend.

3\. Flask checks whether the question matches a predefined response.

4\. If necessary, Python searches the structured knowledge base using keyword-based matching.

5\. The most relevant information is added to a prompt.

6\. Ollama runs the Qwen 2.5:7B model to generate an answer.

7\. Flask returns the answer to the frontend.

8\. React displays the response to the user.



\## Main Features



\- Natural-language question answering.

\- Information about platform sections and functionality.

\- Keyword-based knowledge retrieval.

\- Predefined responses for common questions.

\- Navigation guidance where documented.

\- Fallback responses when information is unavailable.

\- Locally hosted language model.



\## Project Structure



```text

Vodafone Business Assistant/

│

├── backend/

│   └── app.py

│

├── frontend/

│   ├── public/

│   ├── src/

│   ├── package.json

│   ├── package-lock.json

│   └── vite.config.js

│

├── KnowledgeBase.json

├── agentknowledgebase.py

├── requirements.txt

├── .gitignore

└── README.md

```



\## Prerequisites



Install the following before running the project:



\- Python

\- Node.js and npm

\- Ollama

\- Qwen 2.5:7B model



Download the model using:



```bash

ollama pull qwen2.5:7b

```



\## Installation and Setup



\### 1. Clone the repository



```bash

git clone YOUR\_REPOSITORY\_URL

cd YOUR\_PROJECT\_FOLDER

```



Replace `YOUR\_REPOSITORY\_URL` with the actual repository URL and `YOUR\_PROJECT\_FOLDER` with the folder created by Git after cloning.



\### 2. Set up the Python backend



```bash

python -m venv .venv

```



Activate the environment on Windows:



```bash

.venv\\Scripts\\activate

```



Install the dependencies:



```bash

pip install -r requirements.txt

```



\### 3. Run the backend



```bash

cd backend

python app.py

```



The Flask backend runs locally at:



`http://127.0.0.1:5000`



\### 4. Run the frontend



Open a second terminal:



```bash

cd frontend

npm install

npm run dev

```



Open the application in your browser:



`http://localhost:5173`



Keep both the backend and frontend running while using the application.



\## API Endpoints



| Method | Endpoint | Purpose |

|---|---|---|

| GET | `/health` | Checks backend availability |

| POST | `/chat` | Receives a question and returns an answer |



\## Additional Python Utility



`agentknowledgebase.py` is a separate command-line assistant that sends questions and the knowledge base to the locally running Ollama service.



Run it from the main project directory:



```bash

python agentknowledgebase.py

```



Type `exit` to close it.



This utility is separate from the React and Flask browser application.



\## Important Notes and Limitations



\- Qwen 2.5:7B is a pretrained model; it was not trained or fine-tuned as part of this project.

\- The model runs locally through Ollama.

\- Information retrieval uses keyword-based matching.

\- The assistant provides information and navigation guidance; it does not execute platform operations.

\- The prototype does not integrate with live business platform APIs.

\- The backend is configured for local development, not production deployment.

\- The model must be installed and available through Ollama on the machine running the application.



\## Future Improvements



\- Semantic search and embeddings.

\- Improved information retrieval.

\- Conversation memory.

\- Authentication and access control.

\- Integration with authorized platform APIs.

\- Performance monitoring and user feedback.



\## Project Status



Completed prototype.

