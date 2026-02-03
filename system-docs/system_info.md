## Application-at-test information:
# Project Phoenix - Application Profile

## Company
- **Domain:** Cardiovascular image analysis software for medical professionals

## Application Overview
- **Product:** Project Phoenix - web-based echocardiography analysis platform
- **Purpose:** Cardiac measurement workflows, myocardial strain analysis, volumetric analysis
- **Users:** Hospital clinicians (radiologists, cardiologists) - no patient access

## Deployment Model
- **Hosting:** On-premise (hospital-hosted)
- **Tenancy:** Single-tenant per hospital
- **Installation:** Everything bundled in installer, no cloud/CDN dependencies
- **Network:** Hospital internal network

## Architecture

### Frontend
- **Framework:** React
- **Features:** Web viewer for image modalities (X-ray, PET scan etc.)
- **No:** SVG handling, Markdown

### Backend
- **Language:** Unknown
- **Database:** No SQL/NoSQL database (file-based and PACS server storage for DICOM file)
- **Processing:** Hybrid - contouring client-side, segmentation server-side

### Authentication
- **Method:** 100% Active Directory (session-based)
- **Password Management:** Handled entirely by AD