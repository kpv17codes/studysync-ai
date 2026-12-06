# StudySync AI
## Software Requirements Specification (SRS)

**Course:** COMP 425 – Software Engineering  
**Milestone:** Milestone 2 – Requirements Specification  
**Team Members:** Kiamely Pereyra and Massiel Montero  
**Semester:** Fall 2026

---

## 1. Introduction and System Scope

### 1.1 Purpose

StudySync AI is an academic planning application designed to help college students organize their academic responsibilities and manage their study time. The system will allow students to keep track of courses, assignments, exams, deadlines, and available study time in one place.

The purpose of this Software Requirements Specification (SRS) is to define the functional and non-functional requirements of StudySync AI. It establishes what the system is expected to do and provides a basis for future design, development, and testing.

### 1.2 System Scope

StudySync AI will provide college students with tools for managing their academic workload. Students will be able to create an account, manage their courses, record assignments and exams, track deadlines, enter their available study time, and view their academic responsibilities through an organized dashboard and calendar.

The system will also provide an AI-powered study planning feature. The study planner will use information provided by the student, including upcoming academic tasks, deadlines, estimated difficulty, estimated time required, and available study time, to generate personalized study recommendations.

### 1.3 In-Scope Capabilities

The initial version of StudySync AI will include:

- User account registration and login
- Course management
- Assignment and exam management
- Deadline tracking
- Academic dashboard
- Calendar-based organization of academic tasks
- Entry and management of available study time
- AI-generated personalized study plans
- Handling of unsuccessful AI study-plan generation

### 1.4 Out-of-Scope Capabilities

The following capabilities will not be included in the initial version:

- Social networking between students
- Sharing study plans between users
- Direct integration with university learning management systems
- Automatic importing of assignments from external academic systems
- Advanced predictive academic analytics
- Features intended for instructors or university administrators

---

## 2. User Roles

### 2.1 Student

The Student is the primary user of StudySync AI. A student will be able to create and access an account, manage courses, assignments and exams, enter available study time, view upcoming academic responsibilities, and request personalized study plans.

For the initial version of StudySync AI, the system will focus on individual student users. Instructor and administrator roles are outside the current project scope.

## 3. Functional Requirements

The functional requirements define the main actions and capabilities that StudySync AI shall provide to student users.

### 3.1 User Account Management

**FR-101:** The system shall allow a student to create an account using the required account information.

**FR-102:** The system shall allow a registered student to log in using valid credentials.

**FR-103:** The system shall reject a login attempt when the provided credentials are invalid and display an appropriate error message.

**FR-104:** The system shall allow an authenticated student to log out of their account.

### 3.2 Course Management

**FR-201:** The system shall allow an authenticated student to create a course with a course name and other available course information.

**FR-202:** The system shall allow an authenticated student to view their saved courses.

**FR-203:** The system shall allow an authenticated student to update information for an existing course.

**FR-204:** The system shall allow an authenticated student to delete an existing course.
### 3.3 Assignment and Exam Management

**FR-301:** The system shall allow an authenticated student to create an assignment or exam associated with one of their courses.

**FR-302:** The system shall allow a student to enter a title, deadline, estimated difficulty, and estimated time required for an assignment or exam.

**FR-303:** The system shall allow an authenticated student to view their saved assignments and exams.

**FR-304:** The system shall allow an authenticated student to update information for an existing assignment or exam.

**FR-305:** The system shall allow an authenticated student to delete an existing assignment or exam.

**FR-306:** The system shall display upcoming assignments and exams according to their deadlines.

**FR-307:** The system shall indicate when an assignment or exam deadline has passed.

### 3.4 Study Availability

**FR-401:** The system shall allow an authenticated student to enter the days and times they are available to study.

**FR-402:** The system shall allow an authenticated student to update their study availability.

**FR-403:** The system shall allow an authenticated student to remove previously entered study availability.

### 3.5 Dashboard and Calendar

**FR-501:** The system shall provide an authenticated student with a dashboard displaying upcoming academic tasks and deadlines.

**FR-502:** The system shall provide a calendar view of assignments and exams based on their deadlines.

**FR-503:** The system shall allow a student to view academic tasks associated with a selected date.

**FR-504:** The system shall reflect changes to assignments, exams, and deadlines in the student's academic views.

### 3.6 AI Study Plan Generation

**AI Planning Readiness:** Because the AI feature generates personalized study plans rather than classification predictions, StudySync AI evaluates planning readiness based on required input completeness rather than a prediction confidence score. A request is considered ready for generation when 100% of the required planning information defined in FR-606 is available. Requests below this threshold shall follow the missing-information fallback behavior defined in FR-606.

**FR-601:** The system shall allow an authenticated student to request a personalized study plan.

**FR-602:** The system shall use the student's upcoming academic tasks, deadlines, estimated difficulty, estimated time requirements, and available study time when generating a personalized study plan.

**FR-603:** The system shall provide the student with study recommendations that identify which academic tasks should be studied and suggested study periods.

**FR-604:** The system shall display the generated study plan to the student after successful generation.

**FR-605:** If a study plan cannot be generated, the system shall inform the student that generation was unsuccessful rather than displaying an incomplete plan.

**FR-606**: The system shall generate a study plan only when 100% of the required planning information is available. Required information shall include each upcoming task's deadline, estimated difficulty, estimated time required, and at least one available study period. If any required information is missing, the system shall identify the missing information and shall not attempt to generate a study plan.

---

## 4. User Stories and Acceptance Criteria

### US-01: User Account Registration

**User Story:**  
As a student, I want to create an account, so that I can access and manage my academic information.

**Acceptance Criteria:**

**Scenario 1 – Successful Registration**
- **Given** a student provides all required account information,
- **When** the student submits the registration form,
- **Then** the system shall create the account and allow the student to proceed to the application.

**Scenario 2 – Missing Required Information**
- **Given** a student has not provided all required account information,
- **When** the student attempts to submit the registration form,
- **Then** the system shall reject the registration and identify the missing required information.

### US-02: User Login

**User Story:**  
As a registered student, I want to log in to my account, so that I can access my courses, academic tasks, and study plans.

**Acceptance Criteria:**

**Scenario 1 – Successful Login**
- **Given** a registered student provides valid login credentials,
- **When** the student submits the login request,
- **Then** the system shall authenticate the student and provide access to their account.

**Scenario 2 – Invalid Login**
- **Given** a student provides invalid login credentials,
- **When** the student submits the login request,
- **Then** the system shall deny access and display an appropriate error message.

### US-03: Course Management

**User Story:**  
As a student, I want to manage my courses, so that I can organize my academic responsibilities by course.

**Acceptance Criteria:**

**Scenario 1 – Add a Course**
- **Given** an authenticated student provides the required course information,
- **When** the student adds the course,
- **Then** the system shall save the course and make it available in the student's course list.

**Scenario 2 – Missing Course Information**
- **Given** an authenticated student has not provided required course information,
- **When** the student attempts to add the course,
- **Then** the system shall reject the request and identify the missing required information.

### US-04: Assignment and Exam Management

**User Story:**  
As a student, I want to manage my assignments and exams, so that I can keep track of my academic responsibilities and deadlines.

**Acceptance Criteria:**

**Scenario 1 – Add an Academic Task**
- **Given** an authenticated student provides the required information for an assignment or exam,
- **When** the student adds the academic task,
- **Then** the system shall save the task and associate it with the selected course.

**Scenario 2 – Missing Required Task Information**
- **Given** an authenticated student has not provided all required information for an assignment or exam,
- **When** the student attempts to add the academic task,
- **Then** the system shall reject the request and identify the missing required information.

### US-05: Study Availability

**User Story:**  
As a student, I want to enter and manage my available study time, so that my study plans can fit my schedule.

**Acceptance Criteria:**

**Scenario 1 – Add Study Availability**
- **Given** an authenticated student provides a valid day and study time period,
- **When** the student saves their availability,
- **Then** the system shall store the study availability for use in study planning.

**Scenario 2 – Invalid Study Availability**
- **Given** an authenticated student provides incomplete or invalid study availability,
- **When** the student attempts to save it,
- **Then** the system shall reject the request and inform the student that the availability must be corrected.

### US-06: Dashboard and Calendar

**User Story:**  
As a student, I want to view my academic responsibilities through a dashboard and calendar, so that I can see upcoming assignments, exams, and deadlines in an organized way.

**Acceptance Criteria:**

**Scenario 1 – View Academic Schedule**
- **Given** an authenticated student has saved assignments or exams,
- **When** the student opens the dashboard or calendar,
- **Then** the system shall display the student's upcoming academic tasks according to their deadlines.

**Scenario 2 – No Academic Tasks**
- **Given** an authenticated student has no saved assignments or exams,
- **When** the student opens the dashboard or calendar,
- **Then** the system shall display the academic view without upcoming tasks and shall not display nonexistent academic responsibilities.

### US-07: AI Study Plan Generation

**User Story:**  
As a student, I want to generate a personalized study plan based on my academic workload and available study time, so that I can better organize and prioritize my study sessions.

**Acceptance Criteria:**

**Scenario 1 – Successful Study Plan Generation**
- **Given** an authenticated student has upcoming academic tasks with deadlines, estimated difficulty, estimated time requirements, and available study time,
- **When** the student requests a personalized study plan,
- **Then** the system shall generate and display a study plan containing suggested academic tasks and study periods.

**Scenario 2 – Missing Required Information**

- **Given** an authenticated student has an upcoming task missing a deadline, estimated difficulty, or estimated time required, or the student has not entered at least one available study period,
- **When** the student requests a personalized study plan,
- **Then** the system shall identify the missing information and shall not attempt to generate the plan.

**Scenario 3 – Study Plan Generation Failure**
- **Given** an authenticated student has provided the required study-planning information,
- **When** the study plan cannot be successfully generated,
- **Then** the system shall inform the student that study plan generation was unsuccessful and shall not display an incomplete plan.

---

## 5. Non-Functional Requirements

The following non-functional requirements define measurable quality, performance, security, reliability, and usability expectations for StudySync AI.

### 5.1 Performance

**NFR-01**: The system shall display the student's dashboard within 3 seconds for a student account containing up to 100 saved academic tasks.

**NFR-02**: The system shall display saved course, task, and calendar information within 3 seconds for a student account containing up to 100 saved academic tasks.

**NFR-03:** A request to generate a personalized study plan shall either return a result or report a generation failure within 10 seconds.

### 5.2 Security and Privacy

**NFR-04:** All communication involving authentication information or student academic data shall be transmitted through an encrypted HTTPS connection.

**NFR-05:** Student passwords shall not be stored or displayed in readable plain-text form.

**NFR-06:** The system shall prevent an authenticated student from accessing another student's private account information, academic tasks, availability, or generated study plans.

### 5.3 Reliability and AI Failure Handling

**NFR-07:** If the AI study plan service fails or does not return a response within 10 seconds, the system shall display an error message without causing the application to become unusable.

**NFR-08:** A failure of the AI study plan feature shall not prevent the student from accessing their saved courses, assignments, exams, calendar, or study availability.

**NFR-09:** The system shall preserve previously saved student academic information when a study plan generation request fails.

### 5.4 Usability and Accessibility

**NFR-10:** The application interface shall render without horizontal scrolling on screen widths from 320 pixels to 1920 pixels.

**NFR-11:** Text and interactive interface elements shall meet WCAG 2.1 Level AA contrast requirements, including a minimum contrast ratio of 4.5:1 for normal text.

**NFR-12:** All primary interactive controls required to manage courses, assignments, exams, availability, and study plans shall be accessible using keyboard navigation.

---

## 6. Requirements Diagram

The following use case diagram represents the primary interactions between a student and StudySync AI. Each use case corresponds to a user story defined in Section 4.

```mermaid
flowchart LR
    Student([Student])

    subgraph StudySync_AI["StudySync AI"]
        UC01["UC-01: Register Account"]
        UC02["UC-02: Log In"]
        UC03["UC-03: Manage Courses"]
        UC04["UC-04: Manage Assignments and Exams"]
        UC05["UC-05: Manage Study Availability"]
        UC06["UC-06: View Dashboard and Calendar"]
        UC07["UC-07: Generate AI Study Plan"]
    end

    Student --> UC01
    Student --> UC02
    Student --> UC03
    Student --> UC04
    Student --> UC05
    Student --> UC06
    Student --> UC07
```

### 6.1 Use Case to User Story Mapping

| Use Case | Description | User Story |
|---|---|---|
| UC-01 | Register Account | US-01 |
| UC-02 | Log In | US-02 |
| UC-03 | Manage Courses | US-03 |
| UC-04 | Manage Assignments and Exams | US-04 |
| UC-05 | Manage Study Availability | US-05 |
| UC-06 | View Dashboard and Calendar | US-06 |
| UC-07 | Generate AI Study Plan | US-07 |

### 6.2 User Journey / Flowchart

The following flowchart represents a student's primary journey through StudySync AI, including the decision points involved in generating a personalized study plan.

```mermaid
flowchart TD
    A([Student accesses StudySync AI])
    B{Has an account?}
    C[Register account]
    D[Log in]
    E[View dashboard and calendar]
    F[Manage courses]
    G[Manage assignments and exams]
    H[Manage study availability]
    I[Request personalized study plan]
    J{Required study-planning information available?}
    K[Inform student of missing information]
    L[Attempt to generate personalized study plan]
    M{Study plan generated successfully?}
    N[Display personalized study plan]
    O[Inform student that generation was unsuccessful]
    P([Continue managing academic responsibilities])

    A --> B
    B -->|No| C
    C --> D
    B -->|Yes| D
    D --> E

    E --> F
    E --> G
    E --> H

    F --> E
    G --> E
    H --> E

    E --> I
    I --> J

    J -->|No| K
    K --> E

    J -->|Yes| L
    L --> M

    M -->|Yes| N
    M -->|No| O

    N --> P
    O --> E
    P --> E
```
---

## 7. Requirements Traceability Matrix

The Requirements Traceability Matrix (RTM) connects the StudySync AI use cases, functional requirements, non-functional requirements, and user stories. This matrix ensures that the defined requirements are traceable to the user needs they support.

### 7.1 Functional Requirements Traceability

| Use Case | Functional Requirement | User Story |
|---|---|---|
| UC-01 | FR-101 | US-01 |
| UC-02 | FR-102 | US-02 |
| UC-02 | FR-103 | US-02 |
| UC-02 | FR-104 | US-02 |
| UC-03 | FR-201 | US-03 |
| UC-03 | FR-202 | US-03 |
| UC-03 | FR-203 | US-03 |
| UC-03 | FR-204 | US-03 |
| UC-04 | FR-301 | US-04 |
| UC-04 | FR-302 | US-04 |
| UC-04 | FR-303 | US-04 |
| UC-04 | FR-304 | US-04 |
| UC-04 | FR-305 | US-04 |
| UC-04 | FR-306 | US-04 |
| UC-04 | FR-307 | US-04 |
| UC-05 | FR-401 | US-05 |
| UC-05 | FR-402 | US-05 |
| UC-05 | FR-403 | US-05 |
| UC-06 | FR-501 | US-06 |
| UC-06 | FR-502 | US-06 |
| UC-06 | FR-503 | US-06 |
| UC-06 | FR-504 | US-06 |
| UC-07 | FR-601 | US-07 |
| UC-07 | FR-602 | US-07 |
| UC-07 | FR-603 | US-07 |
| UC-07 | FR-604 | US-07 |
| UC-07 | FR-605 | US-07 |
| UC-07 | FR-606 | US-07 |

### 7.2 Non-Functional Requirements Traceability

| NFR | Related Use Case(s) | Related User Story/Stories |
|---|---|---|
| NFR-01 | UC-06 | US-06 |
| NFR-02 | UC-03, UC-04, UC-06 | US-03, US-04, US-06 |
| NFR-03 | UC-07 | US-07 |
| NFR-04 | UC-01–UC-07 | US-01–US-07 |
| NFR-05 | UC-01, UC-02 | US-01, US-02 |
| NFR-06 | UC-02–UC-07 | US-02–US-07 |
| NFR-07 | UC-07 | US-07 |
| NFR-08 | UC-03–UC-07 | US-03–US-07 |
| NFR-09 | UC-07 | US-07 |
| NFR-10 | UC-01–UC-07 | US-01–US-07 |
| NFR-11 | UC-01–UC-07 | US-01–US-07 |
| NFR-12 | UC-03–UC-07 | US-03–US-07 |

## 8. Final Requirements Traceability Matrix

The following matrix compares the original requirements with
the final implementation and available testing evidence.

### 8.1 Functional Requirements

| ID | Requirement | Status | Testing Evidence or Reason |
|---|---|---|---|
| FR-101 | Account registration | Delivered | Registration exercised in backend task tests |
| FR-102 | User login | Delivered | Production manual login test |
| FR-103 | Invalid login rejection | Delivered | test_invalid_login |
| FR-104 | User logout | Delivered | Production manual logout test |
| FR-201 | Create course | Partial | Course name stored with academic tasks |
| FR-202 | View courses | Partial | Course names displayed with tasks |
| FR-203 | Update course | Partial | Course name editable through task management |
| FR-204 | Delete course | Not delivered | Independent course deletion not verified |
| FR-301 | Create academic task | Delivered | test_create_task |
| FR-302 | Task attributes | Delivered | test_create_task_with_attributes |
| FR-303 | View academic tasks | Delivered | test_get_tasks |
| FR-304 | Update academic task | Delivered | test_update_task |
| FR-305 | Delete academic task | Delivered | test_delete_task |
| FR-306 | Display upcoming deadlines | Delivered | Production dashboard testing |
| FR-307 | Indicate overdue tasks | Partial | Past deadlines displayed; no explicit overdue warning verified |
| FR-401 | Enter study availability | Delivered | test_valid_availability_period |
| FR-402 | Update availability | Pending verification | Manual interface test needed |
| FR-403 | Remove availability | Pending verification | Manual interface test needed |
| FR-501 | Academic dashboard | Delivered | Milestone 4 and production manual testing |
| FR-502 | Calendar view | Delivered | AcademicCalendar.test.tsx |
| FR-503 | View tasks by selected date | Pending verification | Specific calendar test needed |
| FR-504 | Reflect academic task changes | Partial | Task updates verified; calendar synchronization pending |
| FR-601 | Request personalized plan | Delivered | test_ai_study_plan |
| FR-602 | Use academic planning inputs | Delivered | test_ai_receives_task_attributes |
| FR-603 | Recommend study periods | Delivered | test_schedule_with_availability_periods |
| FR-604 | Display generated plan | Delivered | Production AI study plan test |
| FR-605 | Handle generation failure | Partial | test_fallback_plan; fallback replaces original failure-only behavior |
| FR-606 | Validate required planning information | Partial | Missing availability and invalid task tests; complete readiness behavior requires verification |

### 8.2 Non-Functional Requirements

| ID | Requirement | Status | Testing Evidence or Reason |
|---|---|---|---|
| NFR-01 | Dashboard loads within 3 seconds | Pending verification | Formal performance measurement needed |
| NFR-02 | Academic information loads within 3 seconds | Pending verification | Formal performance measurement needed |
| NFR-03 | Study plan response within 10 seconds | Pending verification | Live response-time measurement needed |
| NFR-04 | Encrypted HTTPS communication | Partial | Public HTTPS deployment verified; all communication paths not audited |
| NFR-05 | Password protection | Pending verification | Password hashing implementation review needed |
| NFR-06 | Account isolation | Delivered | test_account_isolation, test_saved_plan_account_isolation |
| NFR-07 | AI failure handling | Partial | AI timeout and fallback tests passed; original error and timing requirements not fully verified |
| NFR-08 | Continued access after AI failure | Partial | Fallback behavior verified; complete access scenario requires testing |
| NFR-09 | Preserve saved data after AI failure | Pending verification | Dedicated persistence test needed |
| NFR-10 | Responsive layout | Pending verification | Screen-width testing needed |
| NFR-11 | WCAG AA contrast | Pending verification | Accessibility contrast audit needed |
| NFR-12 | Keyboard accessibility | Pending verification | Keyboard navigation testing needed |

### 8.3 Scope Changes

The final implementation prioritizes academic task management,
authentication, calendar visualization, AI study planning,
and persistent study plan history.

Course information is managed through academic tasks rather
than a fully independent course-management system.

AI failure handling was enhanced through deterministic fallback
scheduling, allowing students to receive study recommendations
when the external AI service is unavailable.

Requirements marked as pending verification require additional
testing before they can be classified as fully delivered.
