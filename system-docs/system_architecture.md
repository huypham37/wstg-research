### 3.2 Network deployment

#### Assumptions
In network deployment, the user will use Project Phoenix as a client-server solution, hosted on a application server and possibly shared between multiple workstations. Typically, one or more PACS servers or remote DICOM nodes are used.
In this environment, the following assumptions may be done:

- Application server machines and PACS servers are protected against both physical access (controlled server room) and unauthorized network access.
- Network and machines within the domain have anti-malware provisions and have up to date OS (with current security updates)
- Firewall is in place to block unwanted/unsafe network traffic
- In case of a medical institution, data privacy and/or safety policies are in place (HIPAA, GDPR)
- All network users are subject to authentication policies
- Installation and removal of software is performed by a qualified person capable of understanding the application configuration (with help of the application IFU) and how it relates to the hosting system and network environment.
- Possible software intrusions on the network are followed up pro-actively by the organization, by maintenance and inspection of audit trail log files

Client machines may be operated by several users intermittently.

Cached data can be expected to remain present for a short period of time only, since persistent storage will be done on the PACS server.

The user can be expected to be a trained medical professional, capable of detecting major inconsistencies in results.

Impact on safety risks will be critical in case of the following:
- Security risk affects the consistency of the data worked with (mix-up of patients or studies)
- Security risk affects the interpretation of critical clinical results (Asset C)

The following diagram gives an overview of this deployment:
# Data Flow Diagram - Project Phoenix System

## Trust Boundaries

| Boundary | Contains |
|----------|----------|
| Application Server | Server File System, Storage service, Studylist Service, Authentication Service, Project Phoenix Web API |
| Image Source | US modality, PACS |
| License Server | License server |
| Client | Client File System, Web Browser |

---

## External Entities

| Entity | Description |
|--------|-------------|
| Installer | Deploys and configures the application |
| Human Administrator | Manages system, reads/writes log files |
| US modality | Ultrasound imaging device |
| PACS | Picture Archiving and Communication System |
| License server | Validates software licenses |
| Human User | End user interacting via browser |

---

## Processes

| Process | What it Processes |
|---------|-------------------|
| Storage service | DICOM file read/write operations, Query/Retrieve/Store requests from imaging sources, Retrieve list of studies and study info |
| Studylist Service | Retrieves and manages list of studies and study info |
| Authentication Service | Processes authentication info (Auth info) for service authorization |
| Project Phoenix Web API | Core API processing configuration, authentication, license validation, and serving GUI/data to clients, Retrieve list of studies and study info |

---

## Datastores

| Datastore | What it Stores |
|-----------|----------------|
| Server File System | [Configuration File, Temporary DICOM cache, Log files] |
| Client File System | [Downloaded PDF, XML, CSV files, Copied files] |

---

## Data Flows

### Installer Flows
- Installer -> Server File System: Deploy

### Human Administrator Flows
- Human Administrator -> Server File System: Configuration Files

### Storage Service Flows
- Storage service <-> US modality: Query/Retrieve/Store
- Storage service <-> PACS: Query/Retrieve/Store
- Storage service -> Server File System (Temporary DICOM Cache): Read/Write DICOM files
- Storage service -> Studylist Service: Retrieve list of studies and study info

### Studylist Service Flows
- Studylist Service -> Authentication Service: Auth info
- Studylist Service -> Storage Service: Retrieve list of studies and studies info

### Project Phoenix Web API Flows
- Project Phoenix Web API -> Authentication Service: Auth info
- Project Phoenix Web API <-> License server: License request
- Project Phoenix Web API -> Web Browser: [Interactions, GUI, Snapshots]
- Project Phoenix Web API -> Server File System: Write logfiles
- Project Phoenix Web API -> Server File System (Configuration File): Read file
- Project Phoenix Web API -> Storage Service: Retrieve list of studies and studies info

### Web Browser Flows
- Project Phoenix Web API -> Web Browser: [Studylist GUI, Redirect to Phoenix]
- Web Browser -> Client File System: [Download PDF, XML, CSV]
- Human User -> Client File System: Copy files
- Web Browser <-> Human User: GUI Interaction
- Web Browser -> Authentication Service: Login
- Web Browser -> Studylist Service: Studylist GUI, Redirect to project phoenix.
