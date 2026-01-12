# Qardia Medical Imaging System - DFD Configuration

# This file defines the Data Flow Diagram structure for threat modeling
 
project:

  name: Qardia Medical Imaging System

  description: Medical imaging analysis platform with PACS integration
 
trust_boundaries:

  - id: pacs_boundary

    name: PACS Trust Boundary

    description: External medical imaging system zone - data from PACS should be treated as untrusted input
 
  - id: client_boundary

    name: Client Trust Boundary

    description: End-user machine zone - user controls this environment, assume potentially compromised
 
  - id: server_boundary

    name: Server Trust Boundary

    description: Internal server zone - controlled infrastructure
 
 
data_flows:

  # PACS server flows

  - source: PACS server

    target: Shared Archive service

    label: DICOM data
 
  - source: Shared Archive service

    target: PACS server

    label: DICOM query/retrieve/store
 
  # Shared Archive service flows

  - source: Shared Archive service

    target: Web Studylist

    label: DICOM data
 
  - source: Shared Archive service

    target: Caas Qardia

    label: Study information
 
  - source: Shared Archive service

    target: File System (server)

    label: DICOM data
 
  - source: File System (server)

    target: Shared Archive service

    label: DICOM data
 
  # Web Studylist flows

  - source: Web Studylist

    target: Browser Client

    label: study/image data
 
  # Browser Client flows

  - source: Browser Client

    target: Human User

    label: Analysis results
 
  - source: Human User

    target: Browser Client

    label: User interaction
 
  - source: Browser Client

    target: Caas Qardia

    label: User interaction
 
  - source: Browser Client

    target: Caas Qardia

    label: Snapshots
 
  - source: Browser Client

    target: File System (client)

    label: Download XML/CSV
 
  # Caas Qardia flows

  - source: Caas Qardia

    target: Browser Client

    label: Analysis Results
 
  - source: Caas Qardia

    target: License manager

    label: License Requests
 
  - source: License manager

    target: Caas Qardia

    label: License information
 
  - source: License manager

    target: Browser Client

    label: License information
 
  - source: Caas Qardia

    target: File System (server)

    label: Config files
 
  - source: File System (server)

    target: Caas Qardia

    label: Config files
 
  - source: Caas Qardia

    target: File System (server)

    label: DICOM images
 
  - source: File System (server)

    target: Caas Qardia

    label: DICOM images
 
  # (Un)Installer flows

  - source: (Un)Installer

    target: File System (server)

    label: Installation files
 
  - source: File System (server)

    target: (Un)Installer

    label: Installation files

 
