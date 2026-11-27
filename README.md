# Elections Data Analytics: A MapReduce Approach to Real-Time Data Analysis

**Course:** Big Data Computing / Big Data Tools and Techniques  
**Institution:** Sapthagiri NPS University, School of Engineering and Technology  
**Department:** Computer Science and Engineering  
**Academic year in report:** 2026-27 (Semester V)  
**Dataset:** 2024 Lok Sabha election results - Karnataka (28 parliamentary constituencies)  
**Build date:** 13 November 2026

## What is included

- `app.py` - interactive Streamlit dashboard with party/constituency filters, a separate election-results CSV uploader, charts, and downloadable results.
- `mapreduce_engine.py` - working local MapReduce pipeline: map, shuffle/sort, and reduce.
- `data_routing.py` - protects the main election dashboard from Exit Poll CSVs accidentally selected in the election-results uploader.
- `exit_poll.py` - validation and aggregation helpers for the added Exit Poll Analysis module.
- `data/exit_poll_demo.csv` - clearly labelled synthetic demonstration responses for the Exit Poll chart.
- `data/exit_poll_responses.csv` - local response file created automatically when the app is run; it stores anonymous responses entered in the app.
- `test_exit_poll.py` - tests for Exit Poll validation and percentage calculations.
- `hadoop_mapper.py` and `hadoop_reducer.py` - Hadoop Streaming-compatible mapper/reducer scripts for optional cluster integration.
- `data/karnataka_lok_sabha_2024.csv` - 28 Karnataka constituency summary records.
- `outputs/` - actual output files produced by running the included engine.
- `assets/` and `screenshots/` - architecture, workflow, chart, and dashboard-preview images used in the report/presentation.
- `REPORT.docx`, `REPORT.pdf`, `PRESENTATION.pptx`, and `PRESENTATION.pdf` - academic deliverables.

## Run in VS Code (Windows)

1. Extract the ZIP file.
2. Open the extracted `Elections_Data_Analytics_MapReduce` folder in VS Code.
3. Open the integrated terminal in that folder.
4. Run:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

5. Streamlit will print a local URL, normally `http://localhost:8501`. Open it in your browser.

Alternatively, double-click `run_app.bat` (it creates the virtual environment, installs dependencies, and launches the dashboard). The first run needs an internet connection to install Python packages.

**Prerequisite:** Python 3.10–3.13 is recommended (the updated code and tests were checked with Python 3.13.5). If dependency installation fails with Python 3.15, install Python 3.13 and create the environment with `py -3.13 -m venv .venv`. The sidebar leadership portraits are loaded from public image URLs, so an internet connection is also needed for those pictures to appear.

## Added feature: Exit Poll Analysis

The dashboard now includes an **Exit Poll Analysis** section. It can display a bundled sample of simulated anonymous responses, accept classroom demonstration responses through a form, or upload a separate Exit Poll CSV. It calculates party-wise response shares, shows constituency-level summaries, and downloads the selected response data as CSV. Only constituency and selected party are collected; no respondent name or contact detail is requested. Manually entered responses are stored locally in `data/exit_poll_responses.csv` on the computer running Streamlit.

**Important upload rule:** use the sidebar's **Upload election-results CSV** only for election results containing `Constituency`, `Winner`, `Winner_Party`, `Winner_Votes`, and `Margin_Votes`. Use the dedicated **Choose Exit Poll responses CSV** uploader inside the Exit Poll Analysis section for anonymous response rows containing `Constituency` and `Party_Preference`. A downloadable CSV template is provided next to that uploader. If an Exit Poll file is accidentally selected in the election-results uploader, the application shows a warning and continues using the bundled Karnataka 2024 dataset instead of stopping with a validation error.

**Important:** the bundled rows are synthetic test data, not real voter responses or official exit-poll results. The percentages describe only the submitted sample and must not be presented as a prediction or result for the full electorate. Any real-world survey must be conducted only in accordance with applicable election rules and a suitable sampling method.

To run the included automated checks:

```powershell
python -m pytest -q
```

The regression suite checks the original 28-row MapReduce results, Exit Poll summaries, and the upload-separation behaviour that prevents an Exit Poll file from replacing the election-results dataset. The dashboard footer credits **@Hruthik BH**.

## Run the MapReduce engine without opening the dashboard

```powershell
python mapreduce_engine.py
```

The engine validates the CSV, divides the input into mapper chunks, emits key/value pairs, groups the same keys in the shuffle/sort phase, and reduces them to party and margin-band summaries. Output CSV and JSON files are written under `outputs/`.

## Dataset and data integrity

The included dataset is a **curated 28-row constituency summary**, not the complete candidate-level ECI statistical dataset. It contains each constituency's elected candidate, party, winner vote total and winning margin. `Runner_Up_Votes_Derived` is calculated as `Winner_Votes - Margin_Votes`; it is included as a derived field, not presented as an independently entered ECI value. Party seat counts computed from the 28 rows are BJP 17, INC 9 and JD(S) 2.

Primary reference: Election Commission of India (ECI), General Election 2024 statistical reports and constituency-wise detailed result. The official data.gov.in catalogue notes that the 2024 detailed resource covers 542 parliamentary constituencies in its statistical report because Surat was unopposed; the dashboard uses only the Karnataka subset (28 seats). Cross-checking references include Election.org's ECI-attributed Karnataka result board and Pollmedia's Karnataka 2024 result table. See the references below and in the academic report.

## Important interpretation limits

- The dashboard is refreshable and interactive, but it is **not connected to a live Election Commission counting API**. “Real-time” in the title is demonstrated as rapid dashboard refresh when a new CSV is uploaded or replaced.
- 28 constituency summary rows are a small academic sample. The project demonstrates MapReduce mechanics; it does not claim a production big-data volume or distributed-cluster benchmark.
- The default engine runs locally with threaded mapper partitions. It is not a Hadoop cluster deployment. The separate Hadoop Streaming scripts are supplied as an optional integration path and have not been run against a live Hadoop cluster here.
- The leadership panel is separate from the 2024 election dataset. As checked on 13 Nov 2026, the current CM label is D. K. Shivakumar. The H. D. Kumaraswamy option is a user-selected **hypothetical 2028 scenario**, not a prediction, endorsement, or fact about a future government.

## Before submission

- Fill in the student name(s) and SRN(s) on the report title page and acknowledgement table.
- Replace `[Faculty Guide Name]` with the actual guide's name and designation.
- Confirm the academic year/semester wording with your faculty if their class template uses a different year.
- Run the app on your laptop and take fresh screenshots from your own execution if your faculty requires student-machine evidence.
- Add your individual contribution statement only after confirming which team members performed each task.

## References / URLs

1. ECI Statistical Reports: https://www.eci.gov.in/statistical-reports/
2. ECI General Election 2024 constituency-wise detailed result PDF: https://www.eci.gov.in/eci-backend/public/all_files/GE-2024-statistical-report/33-Constituency-Wise-Detailed-Result.pdf
3. data.gov.in - Constituency-wise Detailed Result during 2024: https://www.data.gov.in/resource/constituency-wise-detailed-result-during-2024
4. ECI-attributed Karnataka Lok Sabha 2024 result board: https://results.election.ltd/lok-sabha/29/2024
5. Pollmedia - Karnataka 2024 constituency results: https://pollmedia.org/india/state/karnataka?ac_page=1&ac_scope=archive&election=ac&lang=en
6. The Indian Express - Karnataka Lok Sabha 2024 winners: https://indianexpress.com/elections/2024-karnataka-lok-sabha-election-results-a-complete-list-of-winners-9367029/
7. Apache Hadoop Streaming documentation: https://hadoop.apache.org/docs/current/hadoop-streaming/HadoopStreaming.html
8. Streamlit documentation: https://docs.streamlit.io/
9. Plotly Python documentation: https://plotly.com/python/
10. Karnataka CM official website (leadership-panel verification): https://www.dkshivakumar.co.in/
11. Janata Dal (Secular) official image page for H. D. Kumaraswamy: https://jds.ind.in/download.php

**Source access date:** 13 November 2026.
