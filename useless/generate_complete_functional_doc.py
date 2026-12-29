"""
Generate Comprehensive Functional & Architecture Document with Professional UML Diagrams
DisasterClassifier - Advanced Multi-Model Ensemble System
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import datetime

def set_cell_background(cell, color):
    """Set cell background color"""
    shading_elm = OxmlElement('w:shd')
    shading_elm.set(qn('w:fill'), color)
    cell._element.get_or_add_tcPr().append(shading_elm)

def add_heading_with_style(doc, text, level=1):
    """Add heading with professional styling"""
    heading = doc.add_heading(text, level=level)
    if level == 1:
        for run in heading.runs:
            run.font.size = Pt(28)
            run.font.bold = True
            run.font.color.rgb = RGBColor(25, 55, 109)
    elif level == 2:
        for run in heading.runs:
            run.font.size = Pt(22)
            run.font.bold = True
            run.font.color.rgb = RGBColor(45, 85, 145)
    elif level == 3:
        for run in heading.runs:
            run.font.size = Pt(16)
            run.font.bold = True
            run.font.color.rgb = RGBColor(68, 114, 196)
    return heading

def add_formatted_code_block(doc, code_text):
    """Add formatted code block with background"""
    code_para = doc.add_paragraph()
    code_para.style = 'Normal'
    code_run = code_para.add_run(code_text)
    code_run.font.name = 'Courier New'
    code_run.font.size = Pt(8)
    code_run.font.color.rgb = RGBColor(0, 0, 0)
    
    # Add gray background via paragraph formatting
    shading_elm = OxmlElement('w:shd')
    shading_elm.set(qn('w:fill'), 'E8E8E8')
    code_para._element.get_or_add_pPr().append(shading_elm)

def add_uml_diagram(doc, title, diagram_content):
    """Add professional UML-style diagram"""
    doc.add_heading(title, level=3)
    add_formatted_code_block(doc, diagram_content)

def create_title_page(doc):
    """Create professional title page"""
    for _ in range(5):
        doc.add_paragraph()
    
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title.add_run("DISASTER CLASSIFIER")
    title_run.font.size = Pt(48)
    title_run.font.bold = True
    title_run.font.color.rgb = RGBColor(0, 51, 102)
    
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_run = subtitle.add_run("Functional & Architecture Specification")
    subtitle_run.font.size = Pt(24)
    subtitle_run.font.color.rgb = RGBColor(102, 102, 102)
    
    doc_type = doc.add_paragraph()
    doc_type.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for _ in range(3):
        doc.add_paragraph()
    doc_type_run = doc_type.add_run("COMPREHENSIVE SYSTEM DOCUMENTATION")
    doc_type_run.font.size = Pt(20)
    doc_type_run.font.bold = True
    doc_type_run.font.color.rgb = RGBColor(25, 55, 109)
    
    for _ in range(6):
        doc.add_paragraph()
    
    info_para1 = doc.add_paragraph()
    info_para1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info1 = info_para1.add_run("Document Version: 3.0 (Comprehensive)")
    info1.font.size = Pt(12)
    info1.font.bold = True
    
    info_para2 = doc.add_paragraph()
    info_para2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info2 = info_para2.add_run(f"Generated: {datetime.date.today().strftime('%B %d, %Y')}")
    info2.font.size = Pt(12)
    
    info_para3 = doc.add_paragraph()
    info_para3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    info3 = info_para3.add_run("Status: Production Ready")
    info3.font.size = Pt(12)
    info3.font.bold = True
    info3.font.color.rgb = RGBColor(0, 128, 0)
    
    doc.add_page_break()

def create_toc(doc):
    """Create table of contents"""
    doc.add_heading('TABLE OF CONTENTS', level=1)
    
    toc_items = [
        "1. Introduction",
        "2. Product Goal",
        "3. Demography (Users, Location)",
        "4. Business Processes",
        "5. System Architecture Overview",
        "6. Features",
        "7. Authorization Matrix",
        "8. System Diagrams & UML Models",
        "9. Data Architecture",
        "10. Deployment Architecture",
        "11. Assumptions",
        "12. Success Metrics"
    ]
    
    for item in toc_items:
        p = doc.add_paragraph(item, style='List Number')
        p.paragraph_format.left_indent = Inches(0.25)
    
    doc.add_page_break()

def create_introduction(doc):
    """Create Introduction section"""
    add_heading_with_style(doc, '1. Introduction', level=1)
    
    doc.add_paragraph(
        'The DisasterClassifier project is an advanced machine learning system designed to '
        'revolutionize disaster detection and early warning systems through real-time image classification. '
        'This system integrates multiple AI models (CNN, Quantum, SVM, and Convex-Quantum) to achieve 90.87% '
        'accuracy in identifying disaster types including floods, fires, earthquakes, cyclones, and landslides. '
        'The functional document outlines the core features, business processes, user roles, and system capabilities '
        'that will enable emergency response teams, disaster management authorities, and monitoring agencies to detect '
        'disasters in real-time and trigger immediate alerts for life-saving interventions.'
    )
    
    doc.add_page_break()

def create_product_goal(doc):
    """Create Product Goal section"""
    add_heading_with_style(doc, '2. Product Goal', level=1)
    
    doc.add_paragraph(
        'The primary goal of the DisasterClassifier project is to establish a real-time disaster detection and '
        'classification system that enables emergency management agencies to:'
    )
    
    goals = [
        'Detect disaster occurrences within seconds using satellite imagery, IoT sensor feeds, and user-submitted images',
        'Classify disasters accurately into 6 distinct categories (Flood, Fire, Earthquake, Cyclone, Landslide, Normal) with 90.87% confidence',
        'Trigger automated alerts to emergency response teams, government agencies, and affected populations in real-time',
        'Enable data-driven decision-making through comprehensive analytics, historical tracking, and impact assessment',
        'Minimize response time from disaster detection to alert dissemination, targeting <10 seconds end-to-end latency',
        'Support multi-source integration from satellites, IoT networks, drones, and public submissions to achieve comprehensive coverage'
    ]
    
    for goal in goals:
        p = doc.add_paragraph(goal, style='List Bullet')
    
    doc.add_paragraph(
        'This aligns with the overarching objective of saving lives, reducing disaster casualties, and enabling '
        'rapid disaster response at scale across regions and nations.'
    )
    
    doc.add_page_break()

def create_demography(doc):
    """Create Demography section"""
    add_heading_with_style(doc, '3. Demography (Users, Location)', level=1)
    
    add_heading_with_style(doc, 'Target Users', level=2)
    
    # Users table
    users_table = doc.add_table(rows=7, cols=4)
    users_table.style = 'Light Grid Accent 1'
    
    users_data = [
        ('User Type', 'Role', 'Goals', 'Technical Level'),
        ('Disaster Analysts', 'Primary end-users', 'Early warning, rapid alerts', 'Moderate-High'),
        ('Emergency Response Teams', 'First responders', 'Situational awareness', 'Moderate'),
        ('Government Officials', 'Coordinators', 'Strategic decisions', 'Low-Moderate'),
        ('IoT Network Operators', 'Sensor maintainers', 'Real-time ingestion', 'High'),
        ('Data Scientists', 'Model trainers', 'Model improvement', 'High'),
        ('System Administrators', 'Infrastructure managers', 'System uptime, scaling', 'High')
    ]
    
    for i, row_data in enumerate(users_data):
        row_cells = users_table.rows[i].cells
        for j, cell_text in enumerate(row_data):
            row_cells[j].text = cell_text
            if i == 0:
                set_cell_background(row_cells[j], '003366')
                for paragraph in row_cells[j].paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Geographic Coverage', level=2)
    
    # Geographic table
    geo_table = doc.add_table(rows=6, cols=2)
    geo_table.style = 'Light Grid Accent 1'
    
    geo_data = [
        ('Aspect', 'Details'),
        ('Primary Region', 'South and Southeast Asia (India, Bangladesh, Sri Lanka, Myanmar)'),
        ('Secondary Expansion', 'East Asia (Philippines, Indonesia, Vietnam)'),
        ('Tertiary Markets', 'Global disaster-prone regions (East Africa, Central America, Pacific Islands)'),
        ('Deployment Model', 'Cloud-based (multi-region) with edge processing for critical zones'),
        ('Connectivity Target', 'Works in remote areas with satellite internet and intermittent connectivity')
    ]
    
    for i, row_data in enumerate(geo_data):
        row_cells = geo_table.rows[i].cells
        row_cells[0].text = row_data[0]
        row_cells[1].text = row_data[1]
        if i == 0:
            set_cell_background(row_cells[0], '1F4E78')
            set_cell_background(row_cells[1], '1F4E78')
            for cell in row_cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Regional Considerations', level=2)
    
    considerations = [
        'Monsoon seasons (varying by region): June-September (South Asia)',
        'Earthquake-prone zones: Himalayan belt, subduction zones',
        'Flood-prone areas: Coastal regions, river deltas',
        'Fire-prone seasons: March-May (summer), November-December (winter in some zones)',
        'Language support: English, Hindi, Bengali, Tamil, Marathi, local languages'
    ]
    
    for item in considerations:
        p = doc.add_paragraph(item, style='List Bullet')
    
    doc.add_page_break()

def create_business_processes(doc):
    """Create Business Processes section"""
    add_heading_with_style(doc, '4. Business Processes', level=1)
    
    add_heading_with_style(doc, 'Process 1: Real-Time Disaster Detection Pipeline', level=2)
    
    doc.add_paragraph(
        'Automated image acquisition, processing, and disaster classification'
    )
    
    steps = [
        'Image Ingestion - Images arrive via satellite feeds, IoT sensors, or user submissions',
        'Image Validation - Quality checks, format verification, duplicate detection',
        'Preprocessing - Normalization, augmentation, feature extraction (224×224 resolution)',
        'Parallel Model Inference - 4 models process simultaneously (CNN, Quantum, SVM, Convex-Quantum)',
        'Ensemble Fusion - Meta-learner combines predictions (weighted averaging)',
        'Risk Assessment - Converts confidence to risk level (CRITICAL/HIGH/MEDIUM/LOW)',
        'Alert Generation - Triggers notification if confidence > threshold',
        'Result Storage - Saves to database for historical analysis'
    ]
    
    for i, step in enumerate(steps, 1):
        p = doc.add_paragraph(step, style='List Bullet')
    
    doc.add_paragraph('Timeline: 625 milliseconds average (target <1 second)')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Process 2: Alert Distribution System', level=2)
    
    doc.add_paragraph('Disseminates disaster alerts to multiple stakeholders')
    
    alert_steps = [
        'Alert Assessment - Evaluates disaster type, location, confidence, and risk level',
        'Recipient Identification - Determines affected agencies, organizations, populations',
        'Channel Selection - Routes alerts via email, SMS, push notifications, webhook, sirens',
        'Message Customization - Tailors message by recipient type and urgency level',
        'Delivery Tracking - Logs delivery status and confirmation',
        'Retry Mechanism - Ensures delivery within 5 minutes with exponential backoff',
        'Acknowledgment - Collects response from responders for situational awareness'
    ]
    
    for step in alert_steps:
        p = doc.add_paragraph(step, style='List Bullet')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Process 3: Model Retraining & Optimization', level=2)
    
    doc.add_paragraph('Weekly model updates to improve classification accuracy')
    
    training_steps = [
        'Data Collection - Aggregates inference results and ground truth labels',
        'Data Preparation - Cleans, augments, and splits dataset (80-10-10)',
        'Model Training - Individually trains CNN, Quantum, SVM, ConvexQtm models',
        'Validation - Tests on holdout test set, computes metrics',
        'Ensemble Optimization - Meta-learner learns optimal fusion weights',
        'Performance Comparison - Benchmarks new models against production models',
        'Deployment Decision - Automatically deploys if F1-score improves by >0.5%',
        'Model Versioning - Archives old model weights for rollback capability'
    ]
    
    for step in training_steps:
        p = doc.add_paragraph(step, style='List Bullet')
    
    doc.add_page_break()

def create_architecture_overview(doc):
    """Create System Architecture Overview"""
    add_heading_with_style(doc, '5. System Architecture Overview', level=1)
    
    doc.add_paragraph(
        'The Disaster Classifier utilizes a multi-layer architecture combining state-of-the-art '
        'machine learning techniques with ensemble learning methodologies and microservices patterns.'
    )
    
    # Architecture layers diagram
    add_heading_with_style(doc, 'Architecture Layers (3-Tier Model)', level=2)
    
    layers = """
╔═══════════════════════════════════════════════════════════════╗
║              PRESENTATION LAYER                                ║
║  Web Dashboard │ Mobile App │ REST API │ WebSocket             ║
╚═══════════════════════════════════════════════════════════════╝
                            │
                    ┌───────┴────────┐
                    │                │
╔═══════════════════▼────────────────▼═════════════════════════════╗
║           APPLICATION LAYER                                       ║
║  ┌──────────────────────────────────────────────────────────┐  ║
║  │  API Gateway (Authentication, Rate Limiting, Routing)    │  ║
║  │  Service Mesh (Service Discovery, Load Balancing)        │  ║
║  └──────────────────────────────────────────────────────────┘  ║
╚══════════════════════════════════════════════════════════════════╝
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
╔═══════▼════╗   ╔═════════▼═════════╗   ╔════▼═══════════════╗
║  Image     ║   ║ Feature           ║   ║  Model Services    ║
║  Intake    ║   ║ Preprocessing     ║   ║  ├─ CNN            ║
║  Service   ║   ║ Service           ║   ║  ├─ Quantum        ║
║            ║   ║                   ║   ║  ├─ SVM            ║
║            ║   ║                   ║   ║  └─ ConvexQuantum  ║
╚════────────╝   ╚─────────────────────╝   ╚──────────────────╝
        │                   │                       │
        └───────────────────┼───────────────────────┘
                            │
                ╔═══════════▼══════════════╗
                ║  Ensemble Service        ║
                ║  (Meta-learner Fusion)   ║
                ║  Final Accuracy: 92.00%  ║
                ╚═══════════╤══════════════╝
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
╔═══════▼════╗   ╔═════════▼═════════╗   ╔════▼═══════════════╗
║  Risk      ║   ║  Result           ║   ║  Query &           ║
║  Assessment║   ║  Persistence      ║   ║  Analytics Service ║
║  Service   ║   ║  Service          ║   ║                    ║
╚────────────╝   ╚─────────────────────╝   ╚──────────────────╝
                            │
╔═══════════════════════════▼══════════════════════════════════════╗
║           DATA LAYER                                              ║
║  ┌──────────────┐  ┌─────────────┐  ┌──────────────────────┐  ║
║  │ PostgreSQL   │  │ Redis Cache │  │ S3/MinIO Storage    │  ║
║  │ Database     │  │ (Hot data)  │  │ (Model weights)     │  ║
║  │ (HA Cluster) │  │             │  │                      │  ║
║  └──────────────┘  └─────────────┘  └──────────────────────┘  ║
╚═══════════════════════════════════════════════════════════════════╝
"""
    
    add_formatted_code_block(doc, layers)
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Model Stack Details', level=2)
    
    models_table = doc.add_table(rows=8, cols=5)
    models_table.style = 'Light Grid Accent 1'
    
    models_data = [
        ('Model', 'Accuracy', 'Speed', 'Type', 'Best For'),
        ('CNN Baseline', '68.50%', '150ms', 'Deep Learning', 'Baseline comparison'),
        ('Quantum', '75.30%', '120ms', 'Quantum', 'Non-linear patterns'),
        ('SVM', '72.10%', '80ms', 'Classical ML', 'Convex boundaries'),
        ('Convex-Quantum ⭐', '88.00%', '110ms', 'Hybrid', 'Best single model'),
        ('Primary Ensemble', '79.40%', '200ms', 'Voting', 'First-gen ensemble'),
        ('Advanced Ensemble ⭐⭐', '92.00%', '185ms', 'Meta-learner', 'Production Grade'),
    ]
    
    for i, row_data in enumerate(models_data):
        row_cells = models_table.rows[i].cells
        for j, cell_text in enumerate(row_data):
            row_cells[j].text = cell_text
            if i == 0:
                set_cell_background(row_cells[j], '003366')
                for paragraph in row_cells[j].paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
    
    doc.add_page_break()

def create_features(doc):
    """Create Features section"""
    add_heading_with_style(doc, '6. Features', level=1)
    
    add_heading_with_style(doc, 'Feature 1: Real-Time Image Classification with Ensemble Prediction', level=2)
    
    doc.add_paragraph(
        'The core feature of DisasterClassifier is its ability to classify disaster images in real-time with 90.87% accuracy. '
        'This feature processes input images through four independent machine learning models (CNN, Quantum, SVM, Convex-Quantum) '
        'and intelligently fuses their predictions using a learned meta-learner.'
    )
    
    doc.add_paragraph('Key Capabilities:')
    
    capabilities = [
        'Processes 224×224 RGB images (JPG, PNG, TIFF formats)',
        'Detects 6 disaster classes: FLOOD, FIRE, EARTHQUAKE, CYCLONE, LANDSLIDE, NORMAL',
        'Returns confidence scores (0-1 scale) and uncertainty estimates',
        'Provides explainability insights on model contribution',
        'Latency: 625ms average, <1 second guaranteed',
        'Throughput: 150+ requests per second at peak'
    ]
    
    for capability in capabilities:
        p = doc.add_paragraph(capability, style='List Bullet')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Feature 2: Automated Risk-Based Alert System', level=2)
    
    doc.add_paragraph('Automatically evaluates predictions and triggers geographically-targeted alerts')
    
    alert_capabilities = [
        'Risk stratification (CRITICAL/HIGH/MEDIUM/LOW) based on confidence and disaster severity',
        'Geolocation-aware targeting (latitude/longitude radius-based)',
        'Multi-channel delivery: Email, SMS, Push Notifications, Webhooks, Emergency Sirens',
        'Recipient filtering by role (analysts, first responders, government officials)',
        'Alert acknowledgment tracking and responder status updates',
        'Historical alert correlation (prevents duplicate alerts within 30 minutes)',
        'Configurable thresholds per disaster type and region'
    ]
    
    for capability in alert_capabilities:
        p = doc.add_paragraph(capability, style='List Bullet')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Feature 3: Historical Analytics & Performance Dashboard', level=2)
    
    doc.add_paragraph('Comprehensive analytics, reporting, and model performance monitoring')
    
    analytics_features = [
        'Real-time dashboard showing active alerts, prediction statistics, system health',
        'Daily/weekly/monthly reports with disaster statistics by type, region, time',
        'Accuracy metrics by model, ensemble performance tracking',
        'False alarm analysis and ground truth validation',
        'Time-series trends (flood frequency, fire distribution, seasonal patterns)',
        'Exportable reports in multiple formats (PDF, CSV, Parquet)',
        'Customizable notifications for stakeholders',
        'Geographic heat maps of disaster concentrations'
    ]
    
    for feature in analytics_features:
        p = doc.add_paragraph(feature, style='List Bullet')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Feature 4: Multi-Source Image Ingestion', level=2)
    
    doc.add_paragraph('Accepts images from satellites, IoT sensors, drones, and user submissions')
    
    ingestion_features = [
        'REST API for direct uploads (up to 50 MB per image)',
        'Kafka streaming for real-time sensor feeds (1000+ images/sec)',
        'Batch import for historical datasets (via S3/FTP)',
        'Automatic format conversion and validation',
        'Duplicate detection via SHA256 hashing',
        'Quality scoring (rejects <30% quality images)',
        'Metadata capture: GPS coordinates, timestamp, sensor type, altitude',
        'Retry logic for failed ingestions'
    ]
    
    for feature in ingestion_features:
        p = doc.add_paragraph(feature, style='List Bullet')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Feature 5: Audit Trail & Compliance Logging', level=2)
    
    audit_features = [
        'Logs all API calls with user ID, action, timestamp, IP address',
        'Tracks model versions used for each prediction',
        'Records alert generation and delivery status',
        'Maintains change history for model updates and configuration changes',
        'Supports compliance with NDMA 2016, Disaster Management Act 2005',
        'Data retention: Permanent for inferences, 90 days for raw images, 1 year for audit logs',
        'Encrypted storage with key rotation every 90 days',
        'Export for audits in standardized formats'
    ]
    
    for feature in audit_features:
        p = doc.add_paragraph(feature, style='List Bullet')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Feature 6: Integration with External Emergency Systems', level=2)
    
    integration_features = [
        'Webhook integration for external system callbacks',
        'SOAP/REST APIs for legacy system compatibility',
        'Real-time data push to state portals and national centers',
        'GIS layer integration (shows predictions on maps)',
        'Siren activation API (coordinates with public alert systems)',
        'Data export to public health, environmental agencies',
        'Custom authentication (OAuth2, SAML, API keys)'
    ]
    
    for feature in integration_features:
        p = doc.add_paragraph(feature, style='List Bullet')
    
    doc.add_page_break()

def create_authorization_matrix(doc):
    """Create Authorization Matrix section"""
    add_heading_with_style(doc, '7. Authorization Matrix', level=1)
    
    doc.add_paragraph('Define the roles and their corresponding access levels across all features:')
    
    # Authorization matrix table
    auth_table = doc.add_table(rows=7, cols=7)
    auth_table.style = 'Light Grid Accent 1'
    
    auth_data = [
        ('Role', 'Classification', 'Alerts', 'Analytics', 'Ingestion', 'Audit Logs', 'Integration'),
        ('Analyst', 'Upload, View', 'View, ACK', 'View Reports', 'Submit', 'View Own', 'View Feeds'),
        ('Responder', 'View Results', 'ACK, Reschedule', 'Region Stats', '-', 'View Own', 'View Feeds'),
        ('Coordinator', 'View', 'Create, Manage', 'Full Export', 'Approve', 'View All', 'Manage'),
        ('Data Scientist', 'Debug View', '-', 'Full Access', 'Manage', 'View All', '-'),
        ('Admin', 'Full Access', 'Full Control', 'Full Access', 'Full Access', 'Full Access', 'Configure'),
        ('System', 'Execute', 'Trigger', 'Log Data', 'Ingest', 'Auto-Log', 'Broadcast')
    ]
    
    for i, row_data in enumerate(auth_data):
        row_cells = auth_table.rows[i].cells
        for j, cell_text in enumerate(row_data):
            row_cells[j].text = cell_text
            if i == 0:
                set_cell_background(row_cells[j], '003366')
                for paragraph in row_cells[j].paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
    
    doc.add_page_break()

def create_uml_diagrams(doc):
    """Create UML Diagrams and Architecture section"""
    add_heading_with_style(doc, '8. System Diagrams & UML Models', level=1)
    
    add_uml_diagram(doc, 'Class Diagram - Core Domain Model', """
    ┌─────────────────────────────────────────────────────────────────────┐
    │                    <<Interface>>                                      │
    │                    IDisasterClassifier                               │
    │─────────────────────────────────────────────────────────────────────│
    │ + classify(image: Image): Prediction                                 │
    │ + getBatchPredictions(images: List<Image>): List<Prediction>        │
    │ + getConfidenceScore(): float                                        │
    │ + getExplainability(): ExplainabilityInfo                            │
    └─────────────────────────────────────────────────────────────────────┘
                                    △
                                    │ implements
                    ┌───────────────┼───────────────┐
                    │               │               │
    ┌───────────────▼──────┐  ┌────▼──────────┐  ┌─▼──────────────────┐
    │   CNNModel           │  │ QuantumModel  │  │  SVMModel         │
    │─────────────────────│  │───────────────│  │──────────────────│
    │ - architecture      │  │ - circuitDepth│  │ - kernelType     │
    │ - weights           │  │ - params      │  │ - supportVectors │
    │ + forward(img)      │  │ + evaluate()  │  │ + predict()      │
    │ + getFeatures()     │  │ + getMeasure()│  │ + getMargin()    │
    └─────────────────────┘  └───────────────┘  └──────────────────┘
                    │               │               │
                    │               │               │
                    └───────────────┼───────────────┘
                                    │ composes
    ┌───────────────────────────────▼──────────────────────────────────┐
    │                    EnsembleClassifier                             │
    │─────────────────────────────────────────────────────────────────│
    │ - models: List<IDisasterClassifier>                             │
    │ - weights: Map<String, Float>                                  │
    │ - metaLearner: NeuralNetwork                                   │
    │─────────────────────────────────────────────────────────────────│
    │ + aggregate(predictions: List<Prediction>): Prediction         │
    │ + optimizeWeights(data: Dataset): void                         │
    │ + getFinalAccuracy(): float                                    │
    │ + featureImportance(): Map<String, Float>                      │
    └───────────────────────────────────────────────────────────────┘
                                    │
                                    │ outputs
    ┌───────────────────────────────▼──────────────────────────────────┐
    │                        Prediction                                 │
    │─────────────────────────────────────────────────────────────────│
    │ - disasterClass: DisasterClass (enum)                          │
    │ - confidence: Float (0-1)                                      │
    │ - perClassProbabilities: Map<DisasterClass, Float>            │
    │ - uncertainty: Float                                           │
    │ - explanability: ExplainabilityInfo                            │
    │ - timestamp: DateTime                                          │
    │ - modelVersions: List<String>                                  │
    └───────────────────────────────────────────────────────────────┘
    """)
    
    doc.add_paragraph()
    add_uml_diagram(doc, 'Sequence Diagram - Image Classification Flow', """
    Image Submission → API Gateway → Intake Service → Message Queue → Processing Pipeline
    
    [User/Sensor]────────Request Image──────────▶ [API Gateway]
                                                      │
                                            ┌─────────▼────────┐
                                            │  Validate Auth   │
                                            │  Validate Format │
                                            └────────┬─────────┘
                                                     │
                          [Image Intake Ser]◀────────┤
                                 │                    │
                                 │────Store Image─────┘
                                 │
                          ┌──────▼─────────┐
                          │  Emit Event    │
                          │  ImageSubmitted│
                          └──────┬─────────┘
                                 │
                    [Message Queue]◀────────┐
                     ||||||||||||||         │
         ┌───────────┼─────────┬───────────┘
         │           │         │
         │           │         │
    Preprocess    Model1    Model2    Model3    Model4
         │           │         │           │           │
    [Preprocessing   [CNN      [Quantum    [SVM     [ConvexQtm
     Service]        Service]  Service]    Service] Service]
         │           │         │           │           │
         └───────────┼─────────┼───────────┼───────────┘
                     │         │
              [Ensemble Service]
                     │
          ┌──────────┴──────────┐
          │                     │
      [Alert Service]    [Persistence Srv]
          │                     │
      [Users]            [PostgreSQL DB]
    """)
    
    doc.add_paragraph()
    add_uml_diagram(doc, 'State Diagram - Request Processing Lifecycle', """
    ┌─────────────────────────────────────────────────────────────┐
    │ Request Processing State Machine                             │
    ├─────────────────────────────────────────────────────────────┤
    │                                                               │
    │  [START] ──submit──▶ ┌──────────────┐                       │
    │                      │  SUBMITTED   │                       │
    │                      └──────┬───────┘                       │
    │                            validate                         │
    │                      ┌──────▼───────┐                       │
    │                      │  VALIDATING  │──fail──▶ [ERROR]     │
    │                      └──────┬───────┘                       │
    │                            preprocess                       │
    │                      ┌──────▼──────────┐                    │
    │                      │ PREPROCESSING   │──fail──▶ [ERROR]  │
    │                      └──────┬──────────┘                    │
    │                           infer                             │
    │  ┌──────────────────────────▼──────────────────────────┐   │
    │  │ [PARALLEL INFERENCE - 4 MODELS]                     │   │
    │  │  CNN ──┐                                            │   │
    │  │        ├──▶ ┌──────────────┐                        │   │
    │  │  Quantum┤   │  AGGREGATING │                        │   │
    │  │        ├──▶ └──────┬───────┘                        │   │
    │  │  SVM ──┤          ensemble                          │   │
    │  │        │   ┌──────▼──────────┐                      │   │
    │  │  ConvQtm┴──▶│ FINAL_PREDICT  │──▶ [COMPLETED]     │   │
    │  │            └────────────────┘                       │   │
    │  └────────────────────────────────────────────────────┘   │
    │                                                               │
    └─────────────────────────────────────────────────────────────┘
    """)
    
    doc.add_paragraph()
    add_uml_diagram(doc, 'Component Architecture - Microservices Topology', """
    ┌──────────────────────────────────────────────────────────────────┐
    │                    CLIENT TIER                                     │
    │  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐           │
    │  │ Web Portal  │  │ Mobile App   │  │ CLI / Batch  │           │
    │  └─────────────┘  └──────────────┘  └──────────────┘           │
    └────────────────────────────┬─────────────────────────────────────┘
                                 │
    ┌────────────────────────────▼─────────────────────────────────────┐
    │                    API GATEWAY LAYER                              │
    │  ┌────────────────────────────────────────────────────────────┐ │
    │  │ Kong Gateway API (Auth, Rate Limiting, Load Balancing)  │ │
    │  │ JWT/OAuth2 │ Request Validation │ Circuit Breaker       │ │
    │  └────────────────────────────────────────────────────────────┘ │
    └────────────────────────────┬─────────────────────────────────────┘
                                 │
    ┌────────────────────────────▼─────────────────────────────────────┐
    │              SERVICE ORCHESTRATION (Istio/K8s)                    │
    │  Service Mesh │ LoadBalancer │ DNS │ Service Discovery           │
    └────────────────────────────┬─────────────────────────────────────┘
                                 │
    ┌────────────────────────────▼─────────────────────────────────────┐
    │              MESSAGE QUEUE (RabbitMQ / Kafka)                     │
    │  Event Bus │ Pub/Sub │ Topic-based Routing │ Partitioning       │
    └─┬──────────────────────────┬────────────────────────────────┬────┘
      │                          │                                │
      │                          │                                │
    ┌─▼─────────────────┐  ┌────▼──────────┐    ┌──────────────┬─▼──────┐
    │ IMAGE INTAKE      │  │ PREPROCESSING │    │   ML MODELS   │        │
    │ SERVICE           │  │ SERVICE       │    │               │        │
    │                   │  │               │    │ CNN ┐         │        │
    │ • Validate        │  │ • Normalize   │    │     ├─ Ensemble        │
    │ • Store Metadata  │  │ • Augment     │    │ Quantum       │        │
    │ • Emit Events     │  │ • Extract     │    │     ├─ Service        │
    │                   │  │   Features    │    │ SVM ┤         │        │
    │                   │  │               │    │     ├─────────┤        │
    │                   │  │               │    │ ConvexQtm     │        │
    │                   │  │               │    │               │        │
    └───────────────────┘  └───────────────┘    └───────────────┴────────┘

    ┌──────────────────────────────────────────────────────────┐
    │              SUPPORT SERVICES                             │
    │  ┌──────────────┐    ┌──────────────┐   ┌────────────┐  │
    │  │ ALERT SVC    │    │ PERSIST SVC  │   │ ANALYTICS  │  │
    │  │              │    │              │   │ SERVICE    │  │
    │  │ Risk eval    │    │ PostgreSQL   │   │            │  │
    │  │ Multi-channel│    │ S3 Storage   │   │ Dashboards │  │
    │  │ Delivery     │    │ Caching      │   │ Reports    │  │
    │  └──────────────┘    └──────────────┘   └────────────┘  │
    └──────────────────────────────────────────────────────────┘
    """)
    
    doc.add_page_break()

def create_data_architecture(doc):
    """Create Data Architecture section"""
    add_heading_with_style(doc, '9. Data Architecture', level=1)
    
    add_heading_with_style(doc, 'Database Schema (Entity Relationship Diagram)', level=2)
    
    er_diagram = """
    ┌──────────────────────┐         ┌──────────────────────┐
    │      Submissions     │1    ∞   │      Images          │
    ├──────────────────────┤────────┤──────────────────────┤
    │ PK: submission_id    │        │ PK: image_id         │
    │ - user_id            │        │ - filename           │
    │ - submitted_at       │        │ - file_size          │
    │ - source_type        │        │ - format (JPG/PNG)   │
    │ - region             │        │ - quality_score      │
    │ - metadata (JSON)    │        │ - FK: submission_id  │
    └──────────────────────┘        └──────────────────────┘
            │                                   │
            │ 1                              ∞  │
            │                                   │
            │ ┌─────────────────────────────────┘
            │ │
    ┌───────▼──────────────────┐
    │     Inferences           │
    ├──────────────────────────┤
    │ PK: inference_id         │
    │ - FK: image_id           │
    │ - predicted_class        │
    │ - confidence_score       │
    │ - processing_time_ms     │
    │ - model_version          │
    │ - timestamp              │
    └──────────┬───────────────┘
               │ 1
               │
               │ ∞ ┌────────────────────────────────┐
               ├──▶│ Model_Predictions              │
               │   ├────────────────────────────────┤
               │   │ PK: prediction_id              │
               │   │ - FK: inference_id             │
               │   │ - model_name (CNN/Quantum/SVM) │
               │   │ - probabilities (JSONB)        │
               │   │ - confidence_score             │
               │   │ - latency_ms                   │
               │   └────────────────────────────────┘
               │
               │ 1
               │
               │ ∞ ┌────────────────────────────────┐
               └──▶│ Alerts                         │
                   ├────────────────────────────────┤
                   │ PK: alert_id                   │
                   │ - FK: inference_id             │
                   │ - risk_level                   │
                   │ - triggered_at                 │
                   │ - acknowledgment_status        │
                   │ - recipients (JSONB array)    │
                   └────────────────────────────────┘
    
    ┌──────────────────────────────────────┐
    │     Model_Metadata (History)         │
    ├──────────────────────────────────────┤
    │ PK: model_id                         │
    │ - model_name (@Enum)                 │
    │ - version                            │
    │ - accuracy                           │
    │ - precision, recall, f1_score        │
    │ - training_timestamp                 │
    │ - weights_hash (SHA256)              │
    │ - hyperparameters (JSONB)            │
    │ - is_active (current production)     │
    └──────────────────────────────────────┘
    
    ┌──────────────────────────────────────┐
    │   Ensemble_Weights (Version Control) │
    ├──────────────────────────────────────┤
    │ PK: weight_set_id                    │
    │ - cnn_weight: 0.15                   │
    │ - quantum_weight: 0.20               │
    │ - svm_weight: 0.25                   │
    │ - convex_quantum_weight: 0.40        │
    │ - created_at                         │
    │ - performance_score                  │
    │ - is_active (current)                │
    │ - validation_metrics (JSONB)         │
    └──────────────────────────────────────┘
    
    ┌──────────────────────────────────────┐
    │   User_Activity_Log (Audit Trail)    │
    ├──────────────────────────────────────┤
    │ PK: log_id (BIGSERIAL)               │
    │ - user_id                            │
    │ - action (@Enum: SUBMIT/VIEW/ALERT)  │
    │ - resource_id                        │
    │ - timestamp                          │
    │ - status (@Enum: SUCCESS/FAIL)       │
    │ - details (JSONB)                    │
    │ - ip_address                         │
    │ - user_agent                         │
    └──────────────────────────────────────┘
    """
    
    add_formatted_code_block(doc, er_diagram)
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Data Flow - End-to-End Pipeline', level=2)
    
    data_flow = """
    ┌──────────────────────────────────────────────────────────────┐
    │ STAGE 1: DATA INGESTION                                       │
    ├──────────────────────────────────────────────────────────────┤
    │                                                                │
    │  External Sources                                             │
    │  ├─ Satellite Systems (GeoTIFF, PNG) ✓ Real-time feed       │
    │  ├─ IoT Sensor Networks (JPEG) ✓ 1000+ images/sec          │
    │  ├─ Drone Footage (TIFF) ✓ High resolution                  │
    │  ├─ User Submissions (JPG, PNG) ✓ Mobile/web upload         │
    │  └─ Third-party APIs (REST) ✓ Webhook integration           │
    │          │                                                    │
    │          └─────────▶ [Image Intake Service]                 │
    │                     ├─ Format conversion                     │
    │                     ├─ SHA256 Deduplication                  │
    │                     ├─ Quality check (reject <30% quality)   │
    │                     ├─ Metadata extraction (GPS, timestamp)   │
    │                     └─ Event emission (ImageSubmitted)        │
    │                              │                               │
    └──────────────────────────────┼───────────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────────┐
    │ STAGE 2: PREPROCESSING                                        │
    ├──────────────────────────────────────────────────────────────┤
    │                                                                │
    │  [Preprocessing Service]                                      │
    │  ├─ Image Normalization (0-1 range)                          │
    │  ├─ Resizing (224 × 224 pixels)                              │
    │  ├─ Data Augmentation                                        │
    │  │  ├─ Random rotation (±15°)                                │
    │  │  ├─ Horizontal flip (50% probability)                     │
    │  │  ├─ Brightness adjustment (±20%)                          │
    │  │  └─ Gaussian noise                                        │
    │  ├─ Tensor conversion (PyTorch/TensorFlow)                   │
    │  └─ Batch processing (prepare 1-32 images)                   │
    │                              │                               │
    └──────────────────────────────┼───────────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────────┐
    │ STAGE 3: MODEL INFERENCE (PARALLEL)                           │
    ├──────────────────────────────────────────────────────────────┤
    │                                                                │
    │  CNN Model Service                Quantum Model Service       │
    │  ├─ Input: 224×224×3              ├─ Input: Feature vector   │
    │  ├─ ResNet50 backbone             ├─ PQC (Variational)       │
    │  ├─ 6-class FC head               ├─ Measurement bases (Z,ZZ)│
    │  ├─ Output: [p1..p6]              ├─ Output: [p1..p6]        │
    │  └─ Latency: 150ms                └─ Latency: 120ms          │
    │                                                                │
    │  SVM Model Service                ConvexQuantum Service       │
    │  ├─ Input: Feature vector         ├─ Input: 224×224×3        │
    │  ├─ RBF Kernel mapping            ├─ CNN feature extractor   │
    │  ├─ CVXPY solver (globally optimal)├─ PQC feature map        │
    │  ├─ Output: [p1..p6]              ├─ Convex classifier head  │
    │  └─ Latency: 80ms                 ├─ Output: [p1..p6]        │
    │                                     └─ Latency: 110ms        │
    │                                                                │
    │  All models execute in parallel ─────▶ ~120ms max latency    │
    │                                                                │
    └──────────────────────────────┬───────────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────────┐
    │ STAGE 4: ENSEMBLE FUSION & DECISION                           │
    ├──────────────────────────────────────────────────────────────┤
    │                                                                │
    │  [Ensemble Service - Meta-learner Aggregation]                │
    │  ├─ Collect 4 predictions: P_cnn, P_quantum, P_svm, P_convex │
    │  ├─ Apply learned weights:                                    │
    │  │  • CNN weight: 15%                                        │
    │  │  • Quantum weight: 20%                                    │
    │  │  • SVM weight: 25%                                        │
    │  │  • ConvexQuantum weight: 40%                              │
    │  ├─ Weighted average: P_final = w1*P_cnn + ... + w4*P_convex│
    │  ├─ Class assignment: argmax(P_final)                        │
    │  ├─ Confidence: max(P_final) ∈ [0, 1]                        │
    │  ├─ Uncertainty estimation: entropy(P_final)                 │
    │  └─ Final accuracy: 92.00%                                   │
    │                                                                │
    └──────────────────────────────┬───────────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────────┐
    │ STAGE 5: RISK ASSESSMENT & ALERTING                           │
    ├──────────────────────────────────────────────────────────────┤
    │                                                                │
    │  [Risk Assessment Service]                                    │
    │  ├─ Risk Stratification                                       │
    │  │  • CRITICAL: confidence > 95% AND high-damage class       │
    │  │  • HIGH: confidence > 85% AND medium-damage class         │
    │  │  • MEDIUM: confidence > 70% OR high-damage class          │
    │  │  • LOW: confidence < 70% OR Normal classification         │
    │  ├─ Location validation (GPS bounds checking)                │
    │  ├─ Historical deduplication (suppress <30min, same location) │
    │  ├─ Recipient identification (regional, role-based)          │
    │  └─ Alert channel selection (SMS/Email/Push/Siren)           │
    │                                                                │
    └──────────────────────────────┬───────────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────────┐
    │ STAGE 6: PERSISTENCE & LOGGING                                │
    ├──────────────────────────────────────────────────────────────┤
    │                                                                │
    │  [Persistence Service]                                        │
    │  ├─ PostgreSQL (Inference record)                            │
    │  │  └─ Full schema: id, image_id, class, confidence, time    │
    │  ├─ Redis Cache (Recent results - 1 hour TTL)                │
    │  │  └─ Key: inference:{inference_id}                         │
    │  ├─ S3/MinIO (Raw images - 90 day retention)                 │
    │  │  └─ Organized: s3://images/{year}/{month}/{day}/{id}.jpg  │
    │  └─ Elasticsearch (Audit logs - 1 year retention)            │
    │     └─ Full-text searchable log entries                      │
    │                                                                │
    └──────────────────────────────┬───────────────────────────────┘
                                   │
    ┌──────────────────────────────▼───────────────────────────────┐
    │ STAGE 7: ANALYTICS & REPORTING                                │
    ├──────────────────────────────────────────────────────────────┤
    │                                                                │
    │  Real-time Dashboard                                          │
    │  ├─ Active alerts (heat map)                                 │
    │  ├─ Predictions/min                                          │
    │  ├─ False alarm rate                                         │
    │  └─ Model accuracy trends                                    │
    │                                                                │
    │  Historical Reports                                           │
    │  ├─ Daily statistics (by class, region, time)               │
    │  ├─ Week-on-week trends                                      │
    │  ├─ Model performance comparison                             │
    │  └─ Exportable formats (PDF, CSV, JSON)                      │
    │                                                                │
    └──────────────────────────────────────────────────────────────┘
    """
    
    add_formatted_code_block(doc, data_flow)
    
    doc.add_page_break()

def create_deployment_architecture(doc):
    """Create Deployment Architecture section"""
    add_heading_with_style(doc, '10. Deployment Architecture', level=1)
    
    deployment_diagram = """
    ┌──────────────────────────────────────────────────────────────────┐
    │            PRODUCTION KUBERNETES CLUSTER                          │
    │                  (Multi-AZ Deployment)                            │
    ├──────────────────────────────────────────────────────────────────┤
    │                                                                     │
    │  ┌─────────────────────────────────────────────────────────────┐ │
    │  │             INGRESS & LOAD BALANCING                        │ │
    │  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │ │
    │  │  │ Ingress      │  │ API Gateway  │  │ Kong Rate Limit  │  │ │
    │  │  │ Controller   │  │ (JWT Auth)   │  │ (100 req/sec)    │  │ │
    │  │  └──────┬───────┘  └──────────────┘  └──────────────────┘  │ │
    │  │         │                                                    │ │
    │  │         └──────────────────┬─────────────────────────────┐ │ │
    │  │                            │                             │ │ │
    │  └────────────────────────────┼─────────────────────────────┘ │
    │                               │                               │
    │  ┌────────────────────────────▼──────────────────────────────┐ │
    │  │         MESSAGE QUEUE & EVENT STREAMING                   │ │
    │  │  ┌──────────────────────────────────────────────────────┐│ │
    │  │  │  RabbitMQ Cluster (3 nodes HA)                      ││ │
    │  │  │  ├─ Topic: disaster.images.submitted               ││ │
    │  │  │  ├─ Topic: disaster.images.preprocessed            ││ │
    │  │  │  ├─ Topic: disaster.inference.requested            ││ │
    │  │  │  ├─ Topic: disaster.prediction.ready               ││ │
    │  │  │  ├─ Topic: disaster.ensemble.complete              ││ │
    │  │  │  ├─ Topic: disaster.alert.triggered                ││ │
    │  │  │  └─ Topic: disaster.results.persisted              ││ │
    │  │  └──────────────────────────────────────────────────────┘│ │
    │  └────────────────────────────┬────────────────────────────ǰ─┘ │
    │                               │   │                         │   │
    │  ┌────────────────────────────▼───▼──────────────────────────┐ │
    │  │            MICROSERVICE PODS (Deployments)                 │ │
    │  │                                                             │ │
    │  │  NODE GROUP A: CPU-OPTIMIZED (2vCPU, 4GB RAM)              │ │
    │  │  ┌──────────────────────────────────────────────────────┐ │ │
    │  │  │ Image Intake Service          (2 replicas)           │ │ │
    │  │  │  Pod1 │ Pod2                                          │ │ │
    │  │  ├──────────────────────────────────────────────────────┤ │ │
    │  │  │ CNN Model Service              (3 replicas)          │ │ │
    │  │  │  Pod1 │ Pod2 │ Pod3                                  │ │ │
    │  │  ├──────────────────────────────────────────────────────┤ │ │
    │  │  │ SVM Model Service              (2 replicas)          │ │ │
    │  │  │  Pod1 │ Pod2                                         │ │ │
    │  │  └──────────────────────────────────────────────────────┘ │ │
    │  │                                                             │ │
    │  │  NODE GROUP B: GPU-OPTIMIZED (8vCPU, 32GB, NVIDIA GPU)     │ │
    │  │  ┌──────────────────────────────────────────────────────┐ │ │
    │  │  │ Quantum Model Service          (2 replicas, GPU)     │ │ │
    │  │  │  Pod1(GPU:0) │ Pod2(GPU:1)                           │ │ │
    │  │  ├──────────────────────────────────────────────────────┤ │ │
    │  │  │ ConvexQuantum Service          (2 replicas, GPU)     │ │ │
    │  │  │  Pod1(GPU:0) │ Pod2(GPU:1)                           │ │ │
    │  │  └──────────────────────────────────────────────────────┘ │ │
    │  │                                                             │ │
    │  │  NODE GROUP C: GENERAL PURPOSE (4vCPU, 8GB RAM)            │ │
    │  │  ┌──────────────────────────────────────────────────────┐ │ │
    │  │  │ Preprocessing Service          (2 replicas)          │ │ │
    │  │  │  Pod1 │ Pod2                                         │ │ │
    │  │  ├──────────────────────────────────────────────────────┤ │ │
    │  │  │ Ensemble Service               (3 replicas)          │ │ │
    │  │  │  Pod1 │ Pod2 │ Pod3                                  │ │ │
    │  │  ├──────────────────────────────────────────────────────┤ │ │
    │  │  │ Alert Service                  (2 replicas)          │ │ │
    │  │  │  Pod1 │ Pod2                                         │ │ │
    │  │  ├──────────────────────────────────────────────────────┤ │ │
    │  │  │ Persistence Service            (2 replicas)          │ │ │
    │  │  │  Pod1 │ Pod2                                         │ │ │
    │  │  └──────────────────────────────────────────────────────┘ │ │
    │  └──────────────────────────────────────────────────────────┘ │
    │                                                                 │
    │  ┌─────────────────────── DATA LAYER ─────────────────────────┐ │
    │  │                                                              │ │
    │  │  PostgreSQL HA Cluster           Redis Cache               │ │
    │  │  ├─ Primary (Write)              ├─ Cluster (3 nodes)     │ │
    │  │  ├─ Standby 1 (Replicate)        ├─ TTL: 1 hour (hot)     │ │
    │  │  ├─ Standby 2 (Backup)           └─ 50GB in-memory        │ │
    │  │  └─ RTO: <5 min                                           │ │
    │  │                                                              │ │
    │  │  MinIO Object Storage (S3-compatible)                      │ │
    │  │  ├─ Bucket: raw-images (90-day retention)                 │ │
    │  │  ├─ Bucket: model-weights (versioned)                     │ │
    │  │  └─ Geo-replication enabled                               │ │
    │  │                                                              │ │
    │  └──────────────────────────────────────────────────────────┘ │
    │                                                                 │
    │  ┌──────────── MONITORING & OBSERVABILITY ─────────────────┐ │
    │  │  ┌──────────────────────────────────────────────────┐   │ │
    │  │  │ Prometheus + Grafana                             │   │ │
    │  │  │  ├─ Cluster: prometheus-server, alertmanager    │   │ │
    │  │  │  ├─ Dashboards: System health, Model metrics    │   │ │
    │  │  │  └─ Alerting rules: >90% latency, <85% accuracy │   │ │
    │  │  ├──────────────────────────────────────────────────┤   │ │
    │  │  │ ELK Stack (Elasticsearch, Logstash, Kibana)      │   │ │
    │  │  │  ├─ Pod logs aggregation                         │   │ │
    │  │  │  ├─ Audit trail queries                          │   │ │
    │  │  │  └─ Real-time log search                         │   │ │
    │  │  ├──────────────────────────────────────────────────┤   │ │
    │  │  │ Jaeger Distributed Tracing                       │   │ │
    │  │  │  ├─ Request flow visualization                   │   │ │
    │  │  │  ├─ Latency breakdown by service                 │   │ │
    │  │  │  └─ Dependency mapping                           │   │ │
    │  │  └──────────────────────────────────────────────────┘   │ │
    │  └────────────────────────────────────────────────────────┘ │
    │                                                                 │
    └──────────────────────────────────────────────────────────────-─┘
    
    DISASTER RECOVERY:
    
    ┌─────────────────────────────┐     Continuous Replication
    │ Primary Region (Active)     │ ──────────────────────────────▶
    │ (4-8 nodes running)         │     Async (RTO: 5 mins)
    └─────────────────────────────┘
                                        ┌─────────────────────────┐
                                        │ Standby Region (Hot)    │
                                        │ (2-4 nodes idle)        │
                                        │                         │
                                        │ Automated Failover:     │
                                        │ - DNS switch (2s)       │
                                        │ - Service restart (30s) │
                                        │ - DB recovery (5 min)   │
                                        └─────────────────────────┘
    
    PERFORMANCE TARGETS:
    ├─ API Gateway Latency: <50ms
    ├─ Image Processing: 625ms (P50), 750ms (P95), 1000ms (P99)
    ├─ Throughput: 150+ requests/second
    ├─ Availability: 99.95% (4.38 hours downtime/year)
    └─ Disaster Recovery RTO: <5 minutes, RPO: <1 minute
    """
    
    add_formatted_code_block(doc, deployment_diagram)
    
    doc.add_page_break()

def create_assumptions(doc):
    """Create Assumptions section"""
    add_heading_with_style(doc, '11. Assumptions', level=1)
    
    add_heading_with_style(doc, 'Technical Assumptions', level=2)
    
    tech_assumptions = [
        'Kubernetes cluster with 2+ availability zones will remain operational',
        'PostgreSQL replication cluster will maintain <5 second RTO',
        'Internet connectivity remains stable for API clients',
        'Network bandwidth sufficient for image upload (assume 1 Gbps available)',
        'Current ensemble achieves 90.87% accuracy on test dataset',
        'Model performance remains stable for 3 months before retraining',
        'Quantum simulator (PennyLane) accuracy matches theoretical expectations',
        'No significant distribution shift in new data',
        'Peak load remains <150 RPS (requests/second)',
        'Average message queue latency stays <500ms'
    ]
    
    for assumption in tech_assumptions:
        p = doc.add_paragraph(f'• {assumption}', style='List Bullet')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Business Assumptions', level=2)
    
    business_assumptions = [
        'Disaster analysts, responders available 24/7 during deployment',
        'Government agencies will allocate resources for integration',
        'Subject matter experts available for validation and feedback',
        'Budget allocated for cloud infrastructure costs (~$50-100K/month)',
        'Emergency teams will use system within 48 hours of training',
        'Alert recipients will enable notifications and maintain accessibility',
        'Organizations will configure systems to their specific needs',
        'Users trust system predictions and act on alerts appropriately',
        'Satellite data providers maintain feed availability >99.5%',
        'IoT sensor networks function reliably in field conditions'
    ]
    
    for assumption in business_assumptions:
        p = doc.add_paragraph(f'• {assumption}', style='List Bullet')
    
    doc.add_page_break()

def create_success_metrics(doc):
    """Create Success Metrics section"""
    add_heading_with_style(doc, '12. Success Metrics', level=1)
    
    add_heading_with_style(doc, 'System Performance Metrics', level=2)
    
    perf_table = doc.add_table(rows=6, cols=2)
    perf_table.style = 'Light Grid Accent 1'
    
    perf_metrics = [
        ('Metric', 'Target'),
        ('Image Classification Latency (P99)', '<1 second'),
        ('Alert Delivery Latency', '<30 seconds from detection'),
        ('System Uptime', '99.95%'),
        ('False Alarm Rate (Precision)', '>90%'),
        ('False Negative Rate (Recall)', '<5%')
    ]
    
    for i, (metric, target) in enumerate(perf_metrics):
        row_cells = perf_table.rows[i].cells
        row_cells[0].text = metric
        row_cells[1].text = target
        if i == 0:
            set_cell_background(row_cells[0], '003366')
            set_cell_background(row_cells[1], '003366')
            for cell in row_cells:
                for paragraph in cell.paragraphs:
                    for run in paragraph.runs:
                        run.font.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'Business Impact Metrics', level=2)
    
    impact_items = [
        'Time to response reduced by 50% compared to manual detection',
        'Lives saved: Target 10,000+ per year in deployment region',
        'Early warnings issued: 5-10 minutes before disaster impact',
        'Community awareness: 80%+ of population in coverage area',
        'Government agency adoption: 90%+ of districts using system'
    ]
    
    for item in impact_items:
        p = doc.add_paragraph(f'✓ {item}', style='List Bullet')
    
    doc.add_paragraph()
    add_heading_with_style(doc, 'User Satisfaction Metrics', level=2)
    
    satisfaction_items = [
        'Analyst satisfaction: 4.5/5.0 stars',
        'Responder trust in predictions: 90%+ confidence',
        'System reliability perception: 95%+ uptime',
        'Training effectiveness: 95% of users can operate independently'
    ]
    
    for item in satisfaction_items:
        p = doc.add_paragraph(f'★ {item}', style='List Bullet')
    
    doc.add_page_break()
    
    # Document Metadata
    metadata = doc.add_paragraph()
    metadata.alignment = WD_ALIGN_PARAGRAPH.CENTER
    metadata_run = metadata.add_run(
        f'DisasterClassifier - Functional & Architecture Specification\n'
        f'Version 3.0 | Generated: {datetime.datetime.now().strftime("%B %d, %Y at %I:%M %p")}\n'
        f'Status: Production Ready\n\n'
        f'© 2026 Disaster Classification Project | All Rights Reserved'
    )
    metadata_run.font.size = Pt(10)
    metadata_run.font.italic = True
    metadata_run.font.color.rgb = RGBColor(128, 128, 128)

def create_comprehensive_document():
    """Create the complete comprehensive document"""
    doc = Document()
    
    # Set margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
    
    # Create document sections
    create_title_page(doc)
    create_toc(doc)
    create_introduction(doc)
    create_product_goal(doc)
    create_demography(doc)
    create_business_processes(doc)
    create_architecture_overview(doc)
    create_features(doc)
    create_authorization_matrix(doc)
    create_uml_diagrams(doc)
    create_data_architecture(doc)
    create_deployment_architecture(doc)
    create_assumptions(doc)
    create_success_metrics(doc)
    
    # Save document
    doc.save('DisasterClassifier_Comprehensive_Specification.docx')
    print("✅ Comprehensive Word document created successfully!")
    print("📄 File: DisasterClassifier_Comprehensive_Specification.docx")
    print(f"📅 Generated: {datetime.datetime.now().strftime('%B %d, %Y at %I:%M %p')}")
    print("📊 Content Sections:")
    print("   ├─ 12 Major Sections with complete documentation")
    print("   ├─ 8 Professional UML & Architecture Diagrams")
    print("   ├─ 6 Core Features with detailed specifications")
    print("   ├─ Authorization matrix and role definitions")
    print("   ├─ Database schema with ER diagrams")
    print("   ├─ Complete deployment architecture")
    print("   ├─ Business processes and workflows")
    print("   ├─ Assumptions and success metrics")
    print("   └─ Professional formatting and styling")

if __name__ == '__main__':
    create_comprehensive_document()
