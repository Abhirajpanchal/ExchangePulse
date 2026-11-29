from exchangepulse.orchestration import run_local_pipeline

if __name__ == "__main__":
    result = run_local_pipeline()
    print("LOCAL PIPELINE SUCCESS")
    for key, value in result.items():
        print(f"{key}: {value}")
