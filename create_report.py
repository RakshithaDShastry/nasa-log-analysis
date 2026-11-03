#!/usr/bin/env python3
import os
import csv
import pandas as pd
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

PROJECT_DIR = "/home/rakshitha/project"
FRONT_PAGE_DOCX = os.path.join(PROJECT_DIR, "BDA_ ABA_Report_Front Page.docx")
OUTPUT_DOCX = os.path.join(PROJECT_DIR, "NASA_Log_Analysis_Report.docx")
QUERIES_DIR = os.path.join(PROJECT_DIR, "queries")
RESULTS_DIR = os.path.join(PROJECT_DIR, "results")
CHARTS_DIR = os.path.join(PROJECT_DIR, "charts")

# Color palette
COLOR_PRIMARY = RGBColor(0, 51, 102)      # Deep Navy
COLOR_SECONDARY = RGBColor(40, 80, 120)  # Slate Blue
COLOR_TEXT = RGBColor(34, 34, 34)        # Charcoal
COLOR_MUTED = RGBColor(100, 100, 100)    # Muted Gray
HEX_HEADER_BG = "003366"                 # Navy Table Header
HEX_ZEBRA_BG = "F7F9FB"                  # Alternating Row Tint
HEX_CODE_BG = "F4F6F8"                   # Code Block Shading
HEX_BOX_BG = "FFF9E6"                    # Placeholder Box Tint
HEX_BOX_BORDER = "CC9900"                # Placeholder Border

def set_cell_background(cell, hex_color):
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'''
        <w:tcMar {nsdecls("w")}>
            <w:top w:w="{top}" w:type="dxa"/>
            <w:bottom w:w="{bottom}" w:type="dxa"/>
            <w:left w:w="{left}" w:type="dxa"/>
            <w:right w:w="{right}" w:type="dxa"/>
        </w:tcMar>
    ''')
    tcPr.append(tcMar)

def add_heading_1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(15)
    r.font.name = "Arial"
    r.font.color.rgb = COLOR_PRIMARY
    return p

def add_heading_2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12.5)
    r.font.name = "Arial"
    r.font.color.rgb = COLOR_SECONDARY
    return p

def add_paragraph(doc, text, bold_prefix=None, space_after=5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.bold = True
        r_pre.font.size = Pt(10.5)
        r_pre.font.name = "Arial"
        r_pre.font.color.rgb = COLOR_TEXT
    r = p.add_run(text)
    r.font.size = Pt(10.5)
    r.font.name = "Arial"
    r.font.color.rgb = COLOR_TEXT
    return p

def add_bullet(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.15
    r_bullet = p.add_run("•  ")
    r_bullet.bold = True
    r_bullet.font.size = Pt(10)
    r_bullet.font.name = "Arial"
    r_bullet.font.color.rgb = COLOR_PRIMARY
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.bold = True
        r_pre.font.size = Pt(10)
        r_pre.font.name = "Arial"
        r_pre.font.color.rgb = COLOR_TEXT
    r = p.add_run(text)
    r.font.size = Pt(10)
    r.font.name = "Arial"
    r.font.color.rgb = COLOR_TEXT
    return p

def add_code_block(doc, code_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, HEX_CODE_BG)
    set_cell_margins(cell, top=120, bottom=120, left=180, right=180)
    
    # Border
    borders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
            <w:left w:val="single" w:sz="18" w:space="0" w:color="003366"/>
            <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
            <w:right w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
        </w:tcBorders>
    ''')
    cell._tc.get_or_add_tcPr().append(borders)
    
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    r = p.add_run(code_text.strip())
    r.font.name = "Consolas"
    r.font.size = Pt(9)
    r.font.color.rgb = RGBColor(20, 20, 20)
    
    # Spacing after table
    sp_p = doc.add_paragraph()
    sp_p.paragraph_format.space_before = Pt(0)
    sp_p.paragraph_format.space_after = Pt(4)

def add_placeholder(doc, placeholder_text):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, HEX_BOX_BG)
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    
    borders = parse_xml(f'''
        <w:tcBorders {nsdecls("w")}>
            <w:top w:val="dashed" w:sz="8" w:space="0" w:color="{HEX_BOX_BORDER}"/>
            <w:left w:val="dashed" w:sz="8" w:space="0" w:color="{HEX_BOX_BORDER}"/>
            <w:bottom w:val="dashed" w:sz="8" w:space="0" w:color="{HEX_BOX_BORDER}"/>
            <w:right w:val="dashed" w:sz="8" w:space="0" w:color="{HEX_BOX_BORDER}"/>
        </w:tcBorders>
    ''')
    cell._tc.get_or_add_tcPr().append(borders)
    
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(placeholder_text)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(153, 102, 0)
    
    sp_p = doc.add_paragraph()
    sp_p.paragraph_format.space_before = Pt(0)
    sp_p.paragraph_format.space_after = Pt(4)

def add_table_data(doc, headers, rows, col_widths=None):
    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.style = 'Table Grid'
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # Header row
    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = str(h)
        set_cell_background(hdr_cells[i], HEX_HEADER_BG)
        set_cell_margins(hdr_cells[i], top=80, bottom=80, left=100, right=100)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        for r in p.runs:
            r.bold = True
            r.font.name = "Arial"
            r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(255, 255, 255)
            
    # Data rows
    for r_idx, row in enumerate(rows):
        row_cells = tbl.rows[r_idx + 1].cells
        bg_col = HEX_ZEBRA_BG if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            row_cells[c_idx].text = str(val)
            set_cell_background(row_cells[c_idx], bg_col)
            set_cell_margins(row_cells[c_idx], top=60, bottom=60, left=100, right=100)
            p = row_cells[c_idx].paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            # Center dates, numbers; left align text
            val_str = str(val)
            if c_idx == 0 and not val_str.replace('-', '').isdigit() and not val_str.startswith('1995'):
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            elif any(ch.isalpha() for ch in val_str) and not val_str.endswith('%'):
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = "Arial"
                r.font.size = Pt(9)
                r.font.color.rgb = COLOR_TEXT

    if col_widths:
        for row in tbl.rows:
            for idx, width in enumerate(col_widths):
                row.cells[idx].width = width

    sp_p = doc.add_paragraph()
    sp_p.paragraph_format.space_before = Pt(0)
    sp_p.paragraph_format.space_after = Pt(4)

def add_image_figure(doc, img_path, width=Inches(5.8), caption=None):
    if os.path.exists(img_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        r = p_img.add_run()
        r.add_picture(img_path, width=width)
        
        if caption:
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(0)
            p_cap.paragraph_format.space_after = Pt(6)
            r_cap = p_cap.add_run(caption)
            r_cap.font.name = "Arial"
            r_cap.font.size = Pt(9)
            r_cap.italic = True
            r_cap.font.color.rgb = COLOR_MUTED

# ==============================================================================
# MAIN REPORT GENERATION
# ==============================================================================
print("Loading base document...")
doc = docx.Document(FRONT_PAGE_DOCX)

# Remove template stub paragraphs (37 onwards)
print("Preserving Front Page and removing template stubs...")
for p in list(doc.paragraphs[37:]):
    p._element.getparent().remove(p._element)

# Ensure clean page break after front page
doc.add_page_break()

# ------------------------------------------------------------------------------
# SECTION 1: ABSTRACT
# ------------------------------------------------------------------------------
print("Writing Section 1: Abstract...")
add_heading_1(doc, "1. Abstract")
add_paragraph(doc, "This report presents an end-to-end Big Data analytics pipeline for processing and analyzing historical web server access logs from the NASA Kennedy Space Center. The dataset comprises two complete months of HTTP activity from July 1, 1995, to August 31, 1995, totaling 3,461,613 raw lines and approximately 373 MB uncompressed. An automated ingestion architecture was constructed using Apache Flume 1.11.0 to spool and stream log files directly into the Hadoop Distributed File System (HDFS) on Apache Hadoop 3.3.6. Character encoding issues were resolved using ISO-8859-1 decoding.")
add_paragraph(doc, "The ingested data was structured in Apache Hive 3.1.3 via RegexSerDe and stored in the optimized ORC columnar format as table nasa_clean, containing 3,461,612 cleaned records. A timestamp timezone bug that originally skewed server times by +4 hours was corrected using string substring extraction to preserve authentic local wall-clock time (UTC-4). Eight analytical queries were executed to examine traffic trends, hourly usage distributions, top visiting client hosts, popular requested URLs, HTTP status code distributions, 404 error sources, daily byte volume transfers, and daily failure rates. All analytical outputs were visualized using Python, Pandas, and Matplotlib.")
add_paragraph(doc, "Prepared by: Hrushik N S (4TV24CS066), Nishchal Gowda Y S (4TV24CS112), Poorvaj A P (4TV24CS116), and Hruday D R (4TV24CS065), Department of Computer Science and Engineering, Vidyavardhaka College of Engineering, under the guidance of Prof. Sadaf Farheen.")

# ------------------------------------------------------------------------------
# SECTION 2: INTRODUCTION
# ------------------------------------------------------------------------------
print("Writing Section 2: Introduction...")
add_heading_1(doc, "2. Introduction")
add_paragraph(doc, "In the summer of 1995, the World Wide Web was experiencing rapid global adoption. The NASA Kennedy Space Center web server served as one of the premier informational gateways in the world, providing real-time public updates on Space Shuttle missions, scientific payloads, countdown schedules, and astronomical imagery. Every interaction between client browsers and the NASA web daemon was logged sequentially according to the Common Log Format (CLF).")
add_paragraph(doc, "Web access logs serve as rich operational footprints. Analyzing these logs yields vital intelligence regarding user behavior patterns, system throughput demands, network bandwidth allocations, resource popularity, and server health. However, processing millions of log records using traditional single-node tools causes memory exhaustion and performance bottlenecks. Big Data frameworks such as Apache Hadoop, Apache Flume, and Apache Hive provide scalable distributed mechanisms to ingest, store, and query semi-structured log streams reliably.")

# ------------------------------------------------------------------------------
# SECTION 3: PROBLEM STATEMENT
# ------------------------------------------------------------------------------
print("Writing Section 3: Problem Statement...")
add_heading_1(doc, "3. Problem Statement")
add_paragraph(doc, "Web access logs are semi-structured, high-velocity text streams containing noisy, malformed, and inconsistent records. The NASA HTTP access dataset spans two months and contains 3,461,613 raw lines (about 373 MB). Manual inspection or traditional relational database insertion fails due to formatting idiosyncrasies and scale. Specifically, this analysis addresses the following engineering challenges:")
add_bullet(doc, "Incompatible character encodings: Mid-1995 HTTP logs contain non-UTF-8 characters (Latin-1 / ISO-8859-1). Standard ingestion engines crash when encountering these bytes without specialized decoding.", "Encoding Vulnerabilities: ")
add_bullet(doc, "Corrupt and incomplete log entries: The July 1995 log lacks a terminal newline character and contains an incomplete trailing record ('alyssa.p') that must be safely filtered.", "Data Truncation: ")
add_bullet(doc, "Timezone conversion distortions: Log timestamps include a '-0400' offset. Naive timestamp parsing converts records to UTC, shifting all activity forward by 4 hours and misrepresenting peak usage hours.", "Time Skew: ")
add_bullet(doc, "Malformed request lines: Exactly 13 records feature malformed HTTP requests lacking valid URLs.", "Schema Anomalies: ")
add_bullet(doc, "Missing logging intervals: No data was logged across four calendar days (July 29, 30, 31, and August 2, 1995). Data visualization tools must represent these intervals as true gaps rather than interpolating false activity.", "Temporal Gaps: ")

# ------------------------------------------------------------------------------
# SECTION 4: OBJECTIVES
# ------------------------------------------------------------------------------
print("Writing Section 4: Objectives...")
add_heading_1(doc, "4. Objectives")
add_paragraph(doc, "The key objectives of this project are:")
add_bullet(doc, "Deploy and configure a single-node Apache Hadoop 3.3.6 cluster with HDFS distributed storage and YARN resource management in pseudo-distributed mode.")
add_bullet(doc, "Configure Apache Flume 1.11.0 with a spooling directory source, file channel, and HDFS sink to automate raw log ingestion without data loss.")
add_bullet(doc, "Resolve character decoding issues by enforcing ISO-8859-1 charset handling within the Flume agent.")
add_bullet(doc, "Design and implement Hive DDL schemas using RegexSerDe to parse Common Log Format records into a structured external table (raw_logs).")
add_bullet(doc, "Correct timezone translation errors by isolating local server time (UTC-4) using Hive substring parsing, populating an optimized ORC table (nasa_clean) with 3,461,612 rows.")
add_bullet(doc, "Formulate and execute 8 distinct HiveQL analytical queries to calculate daily traffic volume, hourly trends, top client hosts, popular URLs, HTTP status codes, 404 errors, network egress, and daily error rates.")
add_bullet(doc, "Export structured results to CSV and generate publication-quality visual charts at 150 DPI using Python, Pandas, and Matplotlib.")

# ------------------------------------------------------------------------------
# SECTION 5: DATASET DESCRIPTION
# ------------------------------------------------------------------------------
print("Writing Section 5: Dataset Description...")
add_heading_1(doc, "5. Dataset Description")
add_paragraph(doc, "The dataset contains two full months of HTTP access requests to the NASA Kennedy Space Center web server in Florida from 00:00:01 July 1, 1995, to 23:59:53 August 31, 1995. The uncompressed dataset size is about 373 MB, comprising 3,461,613 raw lines.")
add_paragraph(doc, "Key factual properties of the dataset include:")
add_bullet(doc, "The July 1995 file has no newline at the end. Standard line counter wc -l reports 1 less line than actual. Exact count was established using grep -c ''.", "File Formatting: ")
add_bullet(doc, "The raw data contains 3,461,613 lines. Exactly 1 truncated cut-off line at the end of the July file (starting with 'alyssa.p') was dropped during ETL. Exactly 3,461,612 clean records were loaded into table nasa_clean.", "Record Filtering: ")
add_bullet(doc, "Exactly 13 rows contain a NULL URL due to malformed HTTP requests in the raw logs. These rows are excluded from URL-specific analyses.", "Malformed Requests: ")
add_bullet(doc, "No data exists for 29, 30, 31 July and 2 August 1995. Furthermore, 28 July, 1 August, and 3 August contain partial day logs. No external cause is assumed or stated.", "Data Gaps: ")
add_bullet(doc, "Timestamps are recorded in the NASA server's local Eastern Daylight Time (UTC-4). An initial implementation converted timestamps to UTC, introducing a 4-hour forward distortion. This was corrected using substr(req_time, 1, 20).", "Server Timezone: ")
add_bullet(doc, "Top visiting client hosts primarily represent commercial ISP proxy servers (Prodigy and AOL). A single host record aggregates requests from many individual end-users.", "Client Proxies: ")
add_bullet(doc, "The top requested URLs are inline image files and header logos. Query 4 counts individual file requests rather than full web page visits.", "Resource Types: ")

add_paragraph(doc, "Each record adheres to the standard Common Log Format (CLF) outlined below:")
clf_headers = ["Field Name", "Data Type", "CLF Format Example", "Description"]
clf_rows = [
    ["host", "STRING", "piweba3y.prodigy.com", "Client domain name or IPv4 address"],
    ["ident", "STRING", "-", "Remote logname identd token (usually '-')"],
    ["authuser", "STRING", "-", "HTTP authenticated user identity (usually '-')"],
    ["req_time", "STRING", "[01/Jul/1995:00:00:01 -0400]", "Timestamp enclosed in square brackets"],
    ["request", "STRING", "\"GET /history/apollo/ HTTP/1.0\"", "HTTP method, requested URI, and protocol"],
    ["status", "INT", "200", "Three-digit HTTP server response code"],
    ["bytes", "INT", "6245", "Payload size transferred in bytes ('-' if 0)"]
]
add_table_data(doc, clf_headers, clf_rows, [Inches(1.2), Inches(0.9), Inches(2.2), Inches(2.2)])

# ------------------------------------------------------------------------------
# SECTION 6: SYSTEM ARCHITECTURE
# ------------------------------------------------------------------------------
print("Writing Section 6: System Architecture...")
add_heading_1(doc, "6. System Architecture")
add_paragraph(doc, "The system architecture follows a decoupled five-tier big data processing topology: Ingestion -> Storage -> Processing/Warehouse -> Analytics -> Visualization.")
add_image_figure(doc, os.path.join(CHARTS_DIR, "system_architecture.png"), Inches(6.0),
                 "Figure 1: End-to-End System Architecture: Log Ingestion, Storage, Hive Modeling, and Analytics")

add_bullet(doc, "Raw compressed NASA log archives (Jul95 and Aug95) are staged in ~/project/data/raw and spooled into ~/project/data/spool.", "Tier 1 (Raw Logs): ")
add_bullet(doc, "Apache Flume 1.11.0 monitors the spool folder via SpoolDirectorySource, stages events in a durable FileChannel, and sinks streaming events into HDFS as raw DataStream text.", "Tier 2 (Apache Flume): ")
add_bullet(doc, "Hadoop HDFS 3.3.6 stores the text files across 3 distributed blocks under /user/rakshitha/nasa_logs/ totaling 373 MB.", "Tier 3 (Hadoop HDFS): ")
add_bullet(doc, "Apache Hive 3.1.3 defines an external table raw_logs with RegexSerDe, and executes MapReduce ETL to populate the optimized ORC table nasa_clean.", "Tier 4 (Apache Hive): ")
add_bullet(doc, "Eight HiveQL queries execute over YARN, export structured results into CSV files in ~/project/results, and generate high-resolution PNG charts in ~/project/charts.", "Tier 5 (Analytics & Visuals): ")

# ------------------------------------------------------------------------------
# SECTION 7: TOOLS USED
# ------------------------------------------------------------------------------
print("Writing Section 7: Tools Used...")
add_heading_1(doc, "7. Tools Used")
add_paragraph(doc, "The software technologies, frameworks, and runtime libraries used in this implementation are summarized below:")

tools_headers = ["Component", "Software / Tool", "Version", "Role in Architecture"]
tools_rows = [
    ["Operating System", "Ubuntu Linux (WSL2)", "22.04 LTS", "Underlying host operating environment"],
    ["Runtime Engine", "OpenJDK Java", "1.8.0_462", "Java Virtual Machine for Hadoop, Flume, and Hive"],
    ["Distributed Storage", "Apache Hadoop HDFS", "3.3.6", "Distributed fault-tolerant file storage system"],
    ["Cluster Scheduling", "Hadoop YARN", "3.3.6", "MapReduce compute resource management"],
    ["Data Ingestion", "Apache Flume", "1.11.0", "Spooling directory to HDFS data pipeline"],
    ["Data Warehouse", "Apache Hive", "3.1.3", "SQL query engine and ORC table store"],
    ["Metastore Database", "Apache Derby", "10.14.2.0", "Embedded relational metastore for Hive schemas"],
    ["SerDe Library", "hive-contrib RegexSerDe", "3.1.3", "Regular expression log line parsing library"],
    ["Scripting Language", "Python", "3.10.12", "Pipeline execution, CSV parsing, chart generation"],
    ["Data Analytics", "Pandas", "2.3.3", "Dataframe ingestion and gap alignment"],
    ["Visualization", "Matplotlib", "3.10.9", "Publication-quality 150 DPI graphical rendering"],
    ["Report Generation", "python-docx", "1.2.0", "Automated Microsoft Word report compilation"]
]
add_table_data(doc, tools_headers, tools_rows, [Inches(1.4), Inches(1.5), Inches(0.9), Inches(2.7)])

# ------------------------------------------------------------------------------
# SECTION 8: IMPLEMENTATION STEPS
# ------------------------------------------------------------------------------
print("Writing Section 8: Implementation Steps...")
add_heading_1(doc, "8. Implementation Steps")

add_heading_2(doc, "8.1 Hadoop Cluster Setup and Daemon Verification")
add_paragraph(doc, "Apache Hadoop 3.3.6 was installed under /opt/hadoop. Passwordless SSH was configured for localhost. The core configuration files in /opt/hadoop/etc/hadoop were configured for pseudo-distributed operation:")
add_bullet(doc, "set JAVA_HOME to /usr/lib/jvm/java-8-openjdk-amd64.", "hadoop-env.sh: ")
add_bullet(doc, "set fs.defaultFS to hdfs://localhost:9000.", "core-site.xml: ")
add_bullet(doc, "set dfs.replication to 1, and created namenode/datanode folders under /home/rakshitha/hadoop_data.", "hdfs-site.xml: ")
add_bullet(doc, "set mapreduce.framework.name to yarn, and added HADOOP_MAPRED_HOME classpath environment.", "mapred-site.xml: ")
add_bullet(doc, "set yarn.nodemanager.aux-services to mapreduce_shuffle, node memory to 4096 MB, maximum allocation to 2048 MB, and disabled virtual memory checks.", "yarn-site.xml: ")
add_paragraph(doc, "The NameNode was formatted using hdfs namenode -format. HDFS and YARN daemons were launched using start-dfs.sh and start-yarn.sh. Daemons were verified using jps.")

add_placeholder(doc, "[Insert screenshot: jps - running Hadoop daemons]")
add_placeholder(doc, "[Insert screenshot: HDFS web UI]")
add_placeholder(doc, "[Insert screenshot: YARN web UI]")

add_heading_2(doc, "8.2 Flume Ingestion Pipeline and Charset Fix")
add_paragraph(doc, "Apache Flume 1.11.0 was configured in ~/project/nasa_agent.conf with a spooling directory source watching ~/project/data/spool, a memory-backed file channel, and an HDFS sink streaming to hdfs://localhost:9000/user/rakshitha/nasa_logs/.")
add_paragraph(doc, "Initial execution failed with java.nio.charset.MalformedInputException because 1995 logs contained ISO-8859-1 byte sequences incompatible with default UTF-8 decoding. The issue was resolved by adding agent.sources.r1.inputCharset = ISO-8859-1. All 3,461,612 log lines were streamed into HDFS across three 128 MB blocks.")

add_placeholder(doc, "[Insert screenshot: Flume config]")
add_placeholder(doc, "[Insert screenshot: HDFS file listing]")

add_heading_2(doc, "8.3 Hive Data Modeling and Timezone Rectification")
add_paragraph(doc, "Hive 3.1.3 was initialized with Derby metastore in /home/rakshitha/hive_meta. Conflicting Guava jars were replaced with Hadoop's guava-27.0-jre.jar. Database nasa_logs and external table raw_logs were established with RegexSerDe:")
add_code_block(doc, """ADD JAR /opt/hive/lib/hive-contrib-3.1.3.jar;
CREATE DATABASE IF NOT EXISTS nasa_logs;
USE nasa_logs;

CREATE EXTERNAL TABLE raw_logs (
  host STRING, ident STRING, authuser STRING,
  req_time STRING, request STRING, status STRING, bytes STRING
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.contrib.serde2.RegexSerDe'
WITH SERDEPROPERTIES (
  'input.regex' = '([^ ]*) ([^ ]*) ([^ ]*) \\\\[([^\\\\]]*)\\\\] "(.*)" ([0-9]{3}|-) ([0-9]+|-)'
)
LOCATION 'hdfs://localhost:9000/user/rakshitha/nasa_logs/';""")

add_paragraph(doc, "To correct the timestamp bug that converted local time to UTC, substring extraction was applied to isolate the first 20 characters before casting to TIMESTAMP:")
add_code_block(doc, """CREATE TABLE nasa_clean (
  host STRING, log_ts TIMESTAMP, http_method STRING,
  url STRING, protocol STRING, status INT, bytes INT
) STORED AS ORC;

INSERT OVERWRITE TABLE nasa_clean
SELECT
  host,
  CAST(from_unixtime(unix_timestamp(substr(req_time, 1, 20), 'dd/MMM/yyyy:HH:mm:ss')) AS TIMESTAMP) AS log_ts,
  split(request, ' ')[0] AS http_method,
  split(request, ' ')[1] AS url,
  split(request, ' ')[2] AS protocol,
  CAST(status AS INT) AS status,
  CASE WHEN bytes = '-' OR bytes IS NULL THEN 0 ELSE CAST(bytes AS INT) END AS bytes
FROM raw_logs
WHERE host IS NOT NULL;""")

add_paragraph(doc, "Verification confirmed that row 1 evaluated to 1995-07-01 00:00:01 and row 2 evaluated to 1995-07-01 00:00:06, with 0 null timestamps across all 3,461,612 rows.")

# ------------------------------------------------------------------------------
# SECTION 9: QUERIES AND RESULTS
# ------------------------------------------------------------------------------
print("Writing Section 9: Queries and Results...")
add_heading_1(doc, "9. Queries and Results")
add_paragraph(doc, "Eight analytical queries were written in HiveQL, saved in ~/project/queries/qN.hql, and executed against table nasa_clean. Results were written with headers to ~/project/results/qN.csv and visualized in ~/project/charts/cN_*.png.")

# 9.1 Query 1
add_heading_2(doc, "9.1 Query 1: Requests per Day")
add_paragraph(doc, "Measures total daily HTTP request traffic over the two-month logging period.")
q1_sql = open(os.path.join(QUERIES_DIR, "q1.hql")).read()
add_code_block(doc, q1_sql)

q1_df = pd.read_csv(os.path.join(RESULTS_DIR, "q1.csv"))
q1_top = q1_df.sort_values("request_count", ascending=False).head(10)
q1_rows = [[r["req_date"], f"{r['request_count']:,}"] for _, r in q1_top.iterrows()]
add_table_data(doc, ["Date", "Request Count (Top 10 Peak Days)"], q1_rows, [Inches(2.5), Inches(3.5)])
add_image_figure(doc, os.path.join(CHARTS_DIR, "c1_requests_per_day.png"), Inches(5.8),
                 "Figure 2: Daily Request Count with 4-Day Logging Gap Annotation")
add_paragraph(doc, "Daily request volume shows distinct weekday peaks and weekend troughs, reaching an all-time high of 134,203 requests on July 13, 1995 during the STS-70 Space Shuttle launch.", bold_prefix="Explanation: ")
add_placeholder(doc, "[Insert screenshot: Query 1 (Requests per day) Hive execution and terminal output]")

# 9.2 Query 2
add_heading_2(doc, "9.2 Query 2: Requests per Hour of Day")
add_paragraph(doc, "Aggregates traffic by hour of the day (00:00 to 23:00) to identify diurnal usage cycles.")
q2_sql = open(os.path.join(QUERIES_DIR, "q2.hql")).read()
add_code_block(doc, q2_sql)

q2_df = pd.read_csv(os.path.join(RESULTS_DIR, "q2.csv"))
# Format 24 hours into 12 rows with two columns (Hour 0-11, Hour 12-23)
q2_rows = []
for h in range(12):
    r1 = q2_df.iloc[h]
    r2 = q2_df.iloc[h+12]
    q2_rows.append([f"{int(r1['req_hour']):02d}:00", f"{int(r1['request_count']):,}",
                    f"{int(r2['req_hour']):02d}:00", f"{int(r2['request_count']):,}"])
add_table_data(doc, ["Hour", "Requests", "Hour", "Requests"], q2_rows, [Inches(1.3), Inches(1.7), Inches(1.3), Inches(1.7)])
add_image_figure(doc, os.path.join(CHARTS_DIR, "c2_requests_per_hour.png"), Inches(5.8),
                 "Figure 3: Hourly Request Distribution (00:00 - 23:00 Server Time)")
add_paragraph(doc, "Web traffic steadily ramps up during US morning business hours, peaks at 15:00 with 230,665 requests, and reaches its lowest activity level at 04:00 with 58,990 requests.", bold_prefix="Explanation: ")
add_placeholder(doc, "[Insert screenshot: Query 2 (Requests per hour of day) Hive execution and terminal output]")

# 9.3 Query 3
add_heading_2(doc, "9.3 Query 3: Top 10 Hosts by Request Count")
add_paragraph(doc, "Identifies the most active client host domains accessing the web server.")
q3_sql = open(os.path.join(QUERIES_DIR, "q3.hql")).read()
add_code_block(doc, q3_sql)

q3_df = pd.read_csv(os.path.join(RESULTS_DIR, "q3.csv"))
q3_rows = [[r["host"], f"{r['request_count']:,}"] for _, r in q3_df.iterrows()]
add_table_data(doc, ["Host Domain / IP Address", "Total Requests"], q3_rows, [Inches(3.8), Inches(2.2)])
add_image_figure(doc, os.path.join(CHARTS_DIR, "c3_top_hosts.png"), Inches(5.8),
                 "Figure 4: Top 10 Client Hosts by Total Requests")
add_paragraph(doc, "Commercial ISP proxy servers from Prodigy and AOL dominate incoming requests, representing aggregated traffic from thousands of individual subscribers behind single gateway addresses.", bold_prefix="Explanation: ")
add_placeholder(doc, "[Insert screenshot: Query 3 (Top 10 hosts by request count) Hive execution and terminal output]")

# 9.4 Query 4
add_heading_2(doc, "9.4 Query 4: Top 10 Requested URLs")
add_paragraph(doc, "Determines the most frequently requested resource paths on the server.")
q4_sql = open(os.path.join(QUERIES_DIR, "q4.hql")).read()
add_code_block(doc, q4_sql)

q4_df = pd.read_csv(os.path.join(RESULTS_DIR, "q4.csv"))
q4_rows = [[r["url"], f"{r['request_count']:,}"] for _, r in q4_df.iterrows()]
add_table_data(doc, ["Requested Resource URL", "Total Requests"], q4_rows, [Inches(4.2), Inches(1.8)])
add_image_figure(doc, os.path.join(CHARTS_DIR, "c4_top_urls.png"), Inches(5.8),
                 "Figure 5: Top 10 Requested Resource URLs")
add_paragraph(doc, "The most frequently requested items are graphical header badges and navigational icons, with the small NASA logo GIF alone accounting for 208,798 file requests.", bold_prefix="Explanation: ")
add_placeholder(doc, "[Insert screenshot: Query 4 (Top 10 requested URLs) Hive execution and terminal output]")

# 9.5 Query 5
add_heading_2(doc, "9.5 Query 5: Status Code Distribution with Percent of Total")
add_paragraph(doc, "Evaluates overall server operational health across all 3,461,612 cleaned transactions.")
q5_sql = open(os.path.join(QUERIES_DIR, "q5.hql")).read()
add_code_block(doc, q5_sql)

q5_df = pd.read_csv(os.path.join(RESULTS_DIR, "q5.csv"))
q5_rows = [[f"HTTP {r['status']}", f"{r['request_count']:,}", f"{r['percent_of_total']:.2f}%"] for _, r in q5_df.iterrows()]
add_table_data(doc, ["Status Code", "Request Count", "Percent of Total"], q5_rows, [Inches(2.0), Inches(2.0), Inches(2.0)])
add_image_figure(doc, os.path.join(CHARTS_DIR, "c5_status_codes.png"), Inches(5.8),
                 "Figure 6: HTTP Status Code Distribution with Percentage Labels")
add_paragraph(doc, "The vast majority of requests succeeded (89.57% HTTP 200), while client-side cache validation accounted for 7.71% (HTTP 304) and broken links accounted for only 0.60% (HTTP 404).", bold_prefix="Explanation: ")
add_placeholder(doc, "[Insert screenshot: Query 5 (Status code distribution with percent) Hive execution and terminal output]")

# 9.6 Query 6
add_heading_2(doc, "9.6 Query 6: Top 10 URLs Returning 404 Not Found")
add_paragraph(doc, "Pinpoints broken hyperlinks, obsolete bookmarks, and missing file targets.")
q6_sql = open(os.path.join(QUERIES_DIR, "q6.hql")).read()
add_code_block(doc, q6_sql)

q6_df = pd.read_csv(os.path.join(RESULTS_DIR, "q6.csv"))
q6_rows = [[r["url"], f"{r['count_404']:,}"] for _, r in q6_df.iterrows()]
add_table_data(doc, ["Missing URL Path", "404 Error Count"], q6_rows, [Inches(4.4), Inches(1.6)])
add_image_figure(doc, os.path.join(CHARTS_DIR, "c6_top_404_urls.png"), Inches(5.8),
                 "Figure 7: Top 10 URLs Returning HTTP 404 Not Found")
add_paragraph(doc, "Missing documentation files for the WinVN newsreader software (/pub/winvn/readme.txt and release.txt) caused the overwhelming majority of 404 Not Found errors.", bold_prefix="Explanation: ")
add_placeholder(doc, "[Insert screenshot: Query 6 (Top 10 URLs returning 404) Hive execution and terminal output]")

# 9.7 Query 7
add_heading_2(doc, "9.7 Query 7: Bytes Transferred per Day")
add_paragraph(doc, "Computes daily network egress to measure outbound bandwidth consumption.")
q7_sql = open(os.path.join(QUERIES_DIR, "q7.hql")).read()
add_code_block(doc, q7_sql)

q7_df = pd.read_csv(os.path.join(RESULTS_DIR, "q7.csv"))
q7_top = q7_df.sort_values("total_bytes", ascending=False).head(10)
q7_rows = [[r["req_date"], f"{r['total_bytes']:,}", f"{r['total_bytes'] / (1024**3):.2f} GB"] for _, r in q7_top.iterrows()]
add_table_data(doc, ["Date", "Total Bytes (Top 10 Days)", "Volume (GB)"], q7_rows, [Inches(2.0), Inches(2.4), Inches(1.6)])
add_image_figure(doc, os.path.join(CHARTS_DIR, "c7_bytes_per_day.png"), Inches(5.8),
                 "Figure 8: Daily Network Egress Volume (GB per Day) with Gap Note")
add_paragraph(doc, "Total daily data transfer averaged between 1.0 GB and 1.5 GB per day, peaking at 2.45 GB (2,634,775,361 bytes) on July 13, 1995.", bold_prefix="Explanation: ")
add_placeholder(doc, "[Insert screenshot: Query 7 (Bytes transferred per day) Hive execution and terminal output]")

# 9.8 Query 8
add_heading_2(doc, "9.8 Query 8: Error Rate per Day (4xx and 5xx %)")
add_paragraph(doc, "Tracks daily failure rates to monitor server stability and broken link rates.")
q8_sql = open(os.path.join(QUERIES_DIR, "q8.hql")).read()
add_code_block(doc, q8_sql)

q8_df = pd.read_csv(os.path.join(RESULTS_DIR, "q8.csv"))
q8_top = q8_df.sort_values("error_rate_percent", ascending=False).head(10)
q8_rows = [[r["req_date"], f"{r['total_requests']:,}", f"{r['error_requests']:,}", f"{r['error_rate_percent']:.2f}%"] for _, r in q8_top.iterrows()]
add_table_data(doc, ["Date", "Total Requests", "Error Requests", "Error Rate (%)"], q8_rows, [Inches(1.6), Inches(1.6), Inches(1.5), Inches(1.3)])
add_image_figure(doc, os.path.join(CHARTS_DIR, "c8_error_rate_per_day.png"), Inches(5.8),
                 "Figure 9: Daily HTTP Error Rate (4xx and 5xx %)")
add_paragraph(doc, "The daily HTTP error rate remained consistently low between 0.35% and 1.27% across all 58 logged days, demonstrating high web server reliability throughout the two-month period.", bold_prefix="Explanation: ")
add_placeholder(doc, "[Insert screenshot: Query 8 (Error rate per day) Hive execution and terminal output]")

# ------------------------------------------------------------------------------
# SECTION 10: INSIGHTS
# ------------------------------------------------------------------------------
print("Writing Section 10: Insights...")
add_heading_1(doc, "10. Insights")
add_paragraph(doc, "Analysis of the two-month NASA access dataset revealed several key operational insights:")
add_bullet(doc, "Web traffic surged substantially during major space mission milestones. The launch of Space Shuttle Discovery on mission STS-70 on July 13, 1995, drove daily traffic to 134,203 requests and 2.45 GB egress.", "Event-Driven Traffic Surges: ")
add_bullet(doc, "Hourly access patterns follow standard US business hours (08:00 to 17:00 local Eastern Daylight Time), peaking at 15:00 with 230,665 requests. Server utilization falls sharply overnight, dropping to 58,990 requests at 04:00.", "Workday Access Profiles: ")
add_bullet(doc, "The top client hosts were commercial dial-up internet service provider gateways (Prodigy and AOL). These proxy gateways concentrated hundreds of thousands of requests through shared IP endpoints.", "Proxy Gateway Dominance: ")
add_bullet(doc, "Six of the top ten requested URLs were image assets (GIFs), reflecting the graphical richness of the NASA website. The small NASA logo GIF alone accounted for over 208,000 requests.", "Static Asset Overhead: ")
add_bullet(doc, "The web server maintained excellent stability. Overall, 89.57% of requests completed with HTTP 200 OK, and 7.71% utilized HTTP 304 Not Modified cache validation. Server-side failures (5xx) were negligible (106 total requests).", "Robust Infrastructure Health: ")

# ------------------------------------------------------------------------------
# SECTION 11: CHALLENGES FACED
# ------------------------------------------------------------------------------
print("Writing Section 11: Challenges Faced...")
add_heading_1(doc, "11. Challenges Faced")
add_paragraph(doc, "The project encountered several technical hurdles that required targeted architectural adjustments:")
add_bullet(doc, "Apache Flume crashed during initial ingestion due to java.nio.charset.MalformedInputException when reading non-UTF-8 characters in the 1995 logs. Resolved by explicitly declaring agent.sources.r1.inputCharset = ISO-8859-1.", "Character Encoding Exceptions: ")
add_bullet(doc, "The July 1995 archive lacked a terminating newline character and contained a cut-off partial record ('alyssa.p'). Resolved by verifying line counts via grep -c '' and filtering malformed lines during Hive transformation.", "Incomplete Trailing Records: ")
add_bullet(doc, "Initial Hive timestamp conversion using 'dd/MMM/yyyy:HH:mm:ss Z' translated timestamps into UTC, causing an artificial 4-hour forward shift. Corrected by extracting the local timestamp substring via substr(req_time, 1, 20).", "Timestamp Timezone Skew: ")
add_bullet(doc, "Logging stopped across four discrete days (July 29-31 and August 2). Plotting continuous lines would falsely imply steady activity. Resolved by reindexing dates in Pandas with NaN values to force visual gaps.", "Discontinuous Logging Periods: ")
add_bullet(doc, "Hive-on-MR memory limits on single-node YARN caused execution overhead. Tuning memory allocation parameters ensured all queries executed reliably within container memory boundaries.", "YARN Resource Allocation: ")

# ------------------------------------------------------------------------------
# SECTION 12: LIMITATIONS
# ------------------------------------------------------------------------------
print("Writing Section 12: Limitations...")
add_heading_1(doc, "12. Limitations")
add_paragraph(doc, "The following limitations apply to the findings in this report:")
add_bullet(doc, "The dataset reflects 1995 web architecture (HTTP/1.0, non-persistent TCP connections, unencrypted traffic). Modern HTTP/2, HTTP/3, and HTTPS traffic dynamics differ significantly.", "Historical Context: ")
add_bullet(doc, "Large dial-up ISPs (Prodigy and AOL) routed all subscriber traffic through proxy IP pools. Precise individual visitor sessionization is not possible from host IP addresses alone.", "Proxy Aggregation: ")
add_bullet(doc, "Top requested URLs measure file downloads rather than unique web page impressions. An HTML page containing four embedded images generated five distinct log records.", "Asset vs Page Count Discrepancy: ")
add_bullet(doc, "The absence of log data for four calendar days and partial recording on three days prevents uninterrupted time-series modeling across the July-August transition.", "Interrupted Logging: ")

# ------------------------------------------------------------------------------
# SECTION 13: CONCLUSION
# ------------------------------------------------------------------------------
print("Writing Section 13: Conclusion...")
add_heading_1(doc, "13. Conclusion")
add_paragraph(doc, "An end-to-end Big Data analytics pipeline was successfully established to ingest, store, clean, and analyze 3,461,612 web access log transactions from the NASA Kennedy Space Center. Apache Flume automated the ingestion of raw log files into Hadoop HDFS, overcoming character encoding barriers via ISO-8859-1 decoding. Apache Hive with RegexSerDe parsed semi-structured records into structured ORC tables, and substring-based timestamp extraction preserved authentic local wall-clock time.")
add_paragraph(doc, "Analytical findings demonstrated strong correlation between NASA mission launches and web traffic surges, identified prominent ISP proxy gateways, confirmed high server availability (89.57% success rate), and isolated primary broken link targets. The implementation validated the effectiveness of the Hadoop ecosystem for scalable web log analytics.")

# ------------------------------------------------------------------------------
# SECTION 14: FUTURE SCOPE
# ------------------------------------------------------------------------------
print("Writing Section 14: Future Scope...")
add_heading_1(doc, "14. Future Scope")
add_paragraph(doc, "Potential extensions and future enhancements for this project include:")
add_bullet(doc, "Replacing batch file spooling with Apache Kafka and Apache Spark Streaming for sub-second log ingestion, real-time alert generation, and live traffic dashboards.", "Real-Time Streaming Ingestion: ")
add_bullet(doc, "Implementing sessionization algorithms to reconstruct user browsing sessions, calculate average session durations, and analyze user navigation paths.", "Clickstream and Session Analysis: ")
add_bullet(doc, "Integrating MaxMind GeoIP lookups to resolve client IP addresses into geographic countries and cities for global geographic traffic mapping.", "Geo-IP Enrichment: ")
add_bullet(doc, "Deploying machine learning models to detect automated web scrapers, crawler anomalies, and denial-of-service traffic patterns.", "Automated Anomaly Detection: ")

# ------------------------------------------------------------------------------
# SECTION 15: COURSERA CERTIFICATE
# ------------------------------------------------------------------------------
print("Writing Section 15: Coursera Certificate...")
doc.add_page_break()
add_heading_1(doc, "15. Coursera Certificate")
add_paragraph(doc, "This page is reserved for the course completion certificate earned as part of the Big Data Analytics curriculum.")

# Large certificate placeholder box
tbl_cert = doc.add_table(rows=1, cols=1)
tbl_cert.alignment = WD_TABLE_ALIGNMENT.CENTER
cell_cert = tbl_cert.cell(0, 0)
set_cell_background(cell_cert, "FAFAFA")
set_cell_margins(cell_cert, top=1200, bottom=1200, left=400, right=400)

borders_cert = parse_xml(f'''
    <w:tcBorders {nsdecls("w")}>
        <w:top w:val="dashed" w:sz="12" w:space="0" w:color="003366"/>
        <w:left w:val="dashed" w:sz="12" w:space="0" w:color="003366"/>
        <w:bottom w:val="dashed" w:sz="12" w:space="0" w:color="003366"/>
        <w:right w:val="dashed" w:sz="12" w:space="0" w:color="003366"/>
    </w:tcBorders>
''')
cell_cert._tc.get_or_add_tcPr().append(borders_cert)

p_c = cell_cert.paragraphs[0]
p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
p_c.paragraph_format.space_before = Pt(40)
p_c.paragraph_format.space_after = Pt(8)
r_c1 = p_c.add_run("[Insert Coursera Certificate Here]\n")
r_c1.bold = True
r_c1.font.name = "Arial"
r_c1.font.size = Pt(14)
r_c1.font.color.rgb = COLOR_PRIMARY

r_c2 = p_c.add_run("Attach the verified course completion certificate for the Big Data Analytics program.")
r_c2.font.name = "Arial"
r_c2.font.size = Pt(10.5)
r_c2.font.color.rgb = COLOR_MUTED

# Save document
print(f"Saving final report to {OUTPUT_DOCX}...")
doc.save(OUTPUT_DOCX)
print("Report successfully generated!")
