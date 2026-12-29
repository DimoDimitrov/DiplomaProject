# Development plan

The main plan for building Protocol Scanner. Dimo and the AI assistants read it before starting work and change it as the project moves on.

- **What to build, in what order, and when it is done:** this file
- **How the system is built now:** [architecture.md](architecture.md)
- **Why a technology was chosen:** [decisions/](decisions/)
- **Working rules and commands:** [AGENTS.md](../AGENTS.md)

**How to keep it current**

1. When a stage is finished, change its status here and update `architecture.md` in the same commit.
2. When a decision changes, edit the text here and add a line to the change log at the end. Never leave two versions of a decision.
3. AI assistants may update statuses and fix facts. Changes to scope, decisions or the order of stages need Dimo's agreement first.
4. This repository is public. Don't write keys, names, student texts or study results here.

## 1. Scope

A teacher uploads a protocol, course task or course project in Bulgarian or English. The system splits it into parts and reports two separate things for each part: signs of AI writing, and matches with other sources. The teacher decides; the system never gives a verdict or a guilt percentage.

| Must have | If time allows | Not planned |
|---|---|---|
| Login, with roles teacher and student | Library of documents by session | Automatic grades or penalties |
| Upload of DOCX, PDF, JPG and PNG | Feedback from the teacher | Mobile app, Moodle integration |
| OCR for printed and handwritten text | PDF export | Detecting AI-written code |
| Splitting into parts, with manual correction | Page with evaluation results | Searching images across the whole internet |
| Detection of AI signs, with quotes | | Training our own detection model |
| Plagiarism check, and a check of the cited sources | | |
| Image check for course tasks and projects | | |
| Report, history, DOCX export, live progress | | |
| Chat about the report | | |

If time gets short, drop things in this order: library, PDF export, feedback, AI traces in images. File storage stays either way, because uploads and reports need it.

## 2. Stages

| | Stage | Status | Depends on |
|---|---|---|---|
| 0 | Foundation: services, health page, tests, CI | **Done**, 27 Dec 2026 | |
| 1 | File storage | **Done**, 29 Dec 2026 | 0 |
| 2 | Accounts, upload and text extraction | **Next** | 1 |
| 3 | Splitting into parts, with the correction screen | Planned | 2 |
| 4 | Analysis pipeline: jobs, graph, live progress, report | Planned; detection rules wait for the study | 3 |
| 5 | Plagiarism check | Planned | 4 |
| 6 | Real OCR engines | Planned, after a small test of engines | 2 |
| 7 | Image check for course work | Planned | 4, 6 |
| 8 | Chat, history and export | Planned | 4 |
| 9 | Library | If time allows | 8 |
| 10 | Final evaluation, polish, production images | Planned | all |

There are no dates yet. The defence is in June or July 2027, and the last full month before submission is for the written documentation.

Build one stage at a time. Dimo looks at the result before the next one starts.

## 3. Stage 1: file storage

**Goal.** One place for every file the system keeps: uploaded documents, page images, images taken out of documents, and exported reports. Later the library only has to list what is already stored.

**Decision (29 Dec 2026).** One local folder, set by `STORAGE_DIR` (default `/data/files`, the `file-data` Docker volume), used through the `FileStorage` class in `app/external/storage.py`. No extra service and no extra library. S3-compatible storage (SeaweedFS) was tried first and dropped: on one computer it only adds a service, a key and a library, and no extra safety.

**Future scaling.** To serve more users, the backend image can run in Kubernetes, which creates pods based on traffic. Only then do the pods need a filesystem they all share (a shared volume or object storage). Only `storage.py` changes.

### How it works

- **The database holds the facts, the storage holds the bytes.** File names, owners, types and dates are in PostgreSQL. Files are never stored in the database.
- **One flat folder. Each file is named by its ID from the database,** never by the original file name or a student name.
- **A stored file is never overwritten.** This also gives the library its "keep the oldest version" rule.
- **Files are downloaded through the backend,** which checks who owns them. The folder is never served directly.
- **Order of steps.** Saving: write the file, then the database row. Deleting: delete the files, then the rows. Deleting a missing file is not an error, so a failed delete can simply be repeated.
- **Files stay on this computer.** They contain real student data. Moving them elsewhere needs a separate decision about personal data.
- `docker compose down -v` deletes the files as well as the database.

### Done when

1. `docker compose up --build` starts everything without a `.env` file, and the status page shows the storage as up.
2. Save and read back, missing file, second save of the same file refused, delete and delete again work (checked by hand).
3. A file saved before `docker compose down` is still there after `up`.

## 4. Later stages

Each stage gets its own detailed section, like section 3, just before work on it starts.

### Stage 2: accounts, upload and text extraction

- Email and password login; roles teacher and student. Everyone sees only their own documents, and tests prove it.
- DOCX, PDF, JPG and PNG. Files are checked by content and size, not only by name.
- Text is read directly from DOCX and PDF. Embedded images and scanned pages go to the OCR service (still the stub).
- Open: the PDF library. Check the licence; PyMuPDF is AGPL.
- **Done when** every test file is processed or gives a clear error, and deleting a document removes its rows and its files.

### Stage 3: splitting into parts

- Protocols are split into questions and answers, course work into subsections. Heading styles are unreliable in real documents, so combine style, numbering and formatting. An LLM decides only the unclear cases.
- Keep apart what the student didn't write as an explanation: the assignment, code, program output, contents, references.
- Detect the language of each part. The teacher can correct the text, the split and the document type before the analysis.
- **Done when** splitting reaches F1 of 0.90 for each document type, and corrections are saved and used.

### Stage 4: analysis pipeline

- A worker process from the backend image takes jobs from a PostgreSQL table. No Redis or Celery.
- A LangGraph graph with fixed steps: signs from the LLM → quotes checked in code → points scheme in code → report. LLM output is parsed into Pydantic models.
- Names and student numbers are replaced before any text goes to an outside LLM. An automatic test checks outgoing requests.
- Levels: low, medium, high, or "not enough data". Every quote must appear word for word in the part. "High" needs at least two independent signs, one of them about the content.
- Progress events are saved in the database and sent with SSE, so a dropped connection can continue.
- The model, prompt version, tokens and cost of every analysis are saved.
- **Build now with the `fake` LLM.** The signs, points, prompt and real model come from the study, which is still running. Don't invent them. The study's code is then brought in as the first version. Another provider, such as `anthropic`, is one more branch in `llm.py`.
- **Tracing with LangSmith**, to see each step, prompt, token count and error. LangGraph sends the traces itself, and the `langsmith` package is already installed with it.
  - Settings: `LANGSMITH_TRACING=true`, `LANGSMITH_ENDPOINT=https://api.smith.langchain.com`, `LANGSMITH_AGENT_ID=protocol-scanner`, `LANGSMITH_AGENT_ENVIRONMENT=local`, and `LANGSMITH_API_KEY` in `.env`. Register the agent once in LangSmith; don't set `LANGSMITH_PROJECT`.
  - Off by default and in CI, so everything still works without a key.
  - Traces keep the full input and output of every step. Names and student numbers don't have to be removed from them.
  - Set it up with the `langchain-agent-tracing` skill from [langchain-skills](https://github.com/langchain-ai/langchain-skills). It replaces `langsmith-trace`, whose repository (`langsmith-skills`) is deprecated.
- **Done when** a document goes from upload to report, one failed part doesn't stop the rest, no text goes to an outside LLM with a name in it, and an analysis can be followed step by step in LangSmith.

### Stage 5: plagiarism check

- Separate from AI detection, shown side by side with the source, without a percentage.
- Order: other uploaded documents, cited sources, a local Wikipedia index, then TinyFish web search. If the search is unavailable, give the teacher ready-made search links.
- Only short excerpts without names go to the web search, and it can be switched off. Found pages are opened and compared in code. The report says "no source found", never "the text is original".
- Don't build a database of web pages: the search service's terms restrict storing its content.
- Text in quotation marks with a source is not a problem. For Bulgarian text also search in English, because translation can be plagiarism too.
- **Done when** at least 80% of word-for-word copies in the test set are found, each with a working link and both texts.

### Stage 6: OCR engines

- PaddleOCR for printed text and TrOCR for handwriting are the first candidates. A small test decides.
- An LLM never corrects the recognised text, because that would change the student's style. Uncertain lines are highlighted and are not used as signs.
- The graphics card has 8 GB and is shared with Ollama, so the two take turns.
- **Done when** the character error rate is at most 5% for printed and 15% for handwritten text, measured separately for both languages.

### Stage 7: images in course work

- What kind of image it is, whether it has a caption and a source, and whether it matches an image from the cited sources. Compare with perceptual hashes and OpenCV.
- Results: source given, taken without a source, no origin given, or probably the student's own. AI traces are only a hint and never raise the level.
- **Done when** type and origin are right for 90% of the test images.

### Stage 8: chat, history and export

- The chat is a separate LangGraph agent with tools. It answers the teacher's questions about one report, and points to places in the text. It is traced in LangSmith under the same rules as stage 4, with one `thread_id` per conversation.
- History of analyses. DOCX export matches the screen and includes the note about limits.

### Stage 9: library (if time allows)

- A tab with uploaded and generated documents, grouped by session. Each upload sits next to the documents made from its analysis.
- One version of each document is kept, the oldest. Exporting again doesn't add another.
- A link in the chat opens the library at the current session. Deleting an upload deletes its generated documents.
- Built on the storage from stage 1: only a list, a page and the download route are new.
- **Done when** two sessions with two analyses each appear in the right groups, a repeated export adds nothing, and the chat link opens the right section.

### Stage 10: final evaluation and polish

- The final test compares the system with a plain question to the same model, and with the same file given directly to the model.
- Usability test with about five people. A recorded demo in case the network fails at the defence. Production images.

## 5. Data model (draft)

Tables are added by the stage that needs them.

| Table | Main content | Stage |
|---|---|---|
| `users` | Role, login, settings | 2 |
| `documents` | Owner, session, type, status, deletion date | 2 |
| `files` | Document, kind (original, page, image, export), storage key, original name, type, size, SHA-256, date | 2 |
| `sections`, `blocks` | Parts of the document, and text that isn't analysed | 3 |
| `jobs`, `analyses`, `analysis_events` | Work queue, model and prompt version, cost, progress | 4 |
| `assessments` | Level, certainty, signs with quotes, explanation | 4 |
| `source_matches` | Source, address, date, both excerpts | 5 |
| `pages`, `ocr_lines` | Position, kind, text, confidence, correction | 6 |
| `images`, `resources` | Type, caption, origin, cited source | 7 |
| `conversations`, `messages`, `feedback` | Chat and the teacher's opinion | 8 |

The library needs no table of its own: it is a view of `documents`, `analyses` and `files`.

## 6. Open questions

| Question | Needed by |
|---|---|
| Which PDF library? | Stage 2 |
| How are sessions created: by the teacher, or one for each upload? | Stage 2 |
| Final LLM, signs and points | Stage 4, from the study |
| Which OCR engines? | Stage 6 |
| How long are documents kept before they are deleted? | Stage 2 |

## 7. Change log

| Date | Change |
|---|---|
| 27 Dec 2026 | Plan moved into the repository. Replaces the setup plan, whose work is done (stage 0). |
| 27 Dec 2026 | Added file storage as stage 1; the library is built on it. |
| 28 Dec 2026 | No more tests or long docs from the AI (see AGENTS.md): stage 1 was checked by hand, without `storage` tests, a CI storage step or `decisions/0002`. |
| 28 Dec 2026 | LangSmith tracing added to stages 4 and 8. Replaces the earlier decision not to use LangSmith. Traces may contain names and student numbers. |
| 29 Dec 2026 | File storage is a plain folder in a Docker volume instead of SeaweedFS. A shared filesystem only comes with Kubernetes scaling. |
