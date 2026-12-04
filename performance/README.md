# Performance Testing

## Test Environment

- Tool: Locust
- Test date: December 3, 2026
- Environment: Local Docker Compose
- Database: PostgreSQL 17
- Concurrent users: 5
- Spawn rate: 1 user per second
- Duration: 60 seconds

## Running the Test

Install Locust:

```bash
python -m pip install locust
```

Start the application:

```bash
docker compose up -d --build
```

Run the performance test:

```bash
python -m locust -f performance/locustfile.py --host http://localhost:8000 --headless -u 5 -r 1 -t 60s --csv performance/results --html performance/report.html
```

## Results

| Endpoint | Requests | Average (ms) | Maximum (ms) | Failures |
|---|---:|---:|---:|---:|
| Login | 5 | 191 | 231 | 0 |
| Registration | 5 | 253 | 422 | 0 |
| Health check | 9 | 33 | 115 | 0 |
| Saved plans | 33 | 36 | 109 | 0 |
| Study plan generation | 22 | 2693 | 8193 | 0 |
| Task retrieval | 43 | 33 | 92 | 0 |
| Task creation | 15 | 65 | 132 | 0 |
| Overall | 132 | 495 | 8193 | 0 |

## Requirement Evaluation

NFR-03 requires study plan generation within 10 seconds. All 22 completed study plan generation requests satisfied this threshold.

- Average generation time: 2.69 seconds
- Median generation time: 1.70 seconds
- 95th percentile: approximately 7.80 seconds
- Maximum generation time: 8.19 seconds
- Overall failure rate: 0%
- Throughput: approximately 2.20 requests per second

**Result: PASS under the tested workload.**

## Evidence

- [Locust test script](locustfile.py)
- [HTML performance report](report.html)
- [Request statistics](results_stats.csv)
- [Statistics history](results_stats_history.csv)
- [Failure results](results_failures.csv)
- [Exception results](results_exceptions.csv)

## Limitations

The test used five concurrent users in a local Docker environment. Results do not establish production performance or scalability under heavier workloads. Both valid AI-generated and fallback plans were accepted.

Locust reported a CSV writer error during shutdown. However, the final statistics file was verified against the terminal output and contained all 132 completed requests.