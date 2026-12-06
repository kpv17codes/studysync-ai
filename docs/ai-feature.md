# AI Feature Documentation

## 1. Overview

StudySync AI uses Groq to prioritize academic tasks and generate personalized study plans based on a student's workload and available study time.

## 2. Input Data

The study planner considers:

- Academic task titles
- Course names
- Deadlines
- Priority levels
- Difficulty levels
- Estimated study hours
- Available study periods

## 3. AI Processing

The backend sends task information to the Groq AI service to obtain a recommended task order. The response is validated before being used by the scheduling algorithm.

The scheduling algorithm assigns study sessions based on task workload, deadlines, and available study periods.

## 4. Failure Handling

If the AI service is unavailable, times out, or returns an invalid response, the application uses a deterministic fallback scheduling algorithm.

This allows students to receive study recommendations without depending entirely on the external AI service.

## 5. Evaluation Results

A total of 73 automated tests related to AI integration, scheduling, availability, and response validation passed in 5.93 seconds.

| Evaluation Scenario | Result |
|---|---|
| Priority-based fallback scheduling | Pass |
| Deadline constraints | Pass |
| Difficulty-based fallback scheduling | Pass |
| Multiple availability periods | Pass |
| Limited study time | Pass |
| Empty task handling | Pass |
| Overlapping availability validation | Pass |
| Workload constraints | Pass |
| AI service failure and fallback | Pass |
| Invalid AI response handling | Pass |

Live production testing also confirmed that the application generated and saved an AI study plan within a 180-minute availability window.

## 6. Known Limitations

- AI recommendations may not always provide the optimal distribution of study time.
- The scheduler may allocate equal study time to tasks with different estimated workloads.
- AI-generated recommendations depend on the accuracy of student-provided information.
- AI prioritization depends on the availability of an external service.
- Automated tests do not guarantee the quality of every live AI recommendation.

## 7. Ethical and Privacy Considerations

StudySync AI is intended to support academic planning rather than replace student decision-making.

Students should review generated study plans and adjust their schedules when necessary.

The application should avoid sending unnecessary personal information to the external AI service. Students should not include sensitive personal information in academic task descriptions.

## 8. Future Improvements

- Improve workload allocation for urgent tasks.
- Provide explanations for AI prioritization decisions.
- Expand live AI evaluation across different academic workloads.
- Improve scheduling personalization.
- Provide more flexible study session durations.
