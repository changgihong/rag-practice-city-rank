.PHONY: models infra stop-infra ai backend frontend ingest test setup \
	start stop-ai stop-backend stop-frontend stop

models:
	ollama pull granite4.1:3b
	ollama pull bge-m3

infra:
	docker compose -f infra/docker-compose.yml up -d

stop-infra:
	docker compose -f infra/docker-compose.yml down

ai:
	cd ai-server && uv run uvicorn app.main:app --reload --port 8000

ingest:
	curl -X POST http://localhost:8000/ingest

test:
	cd ai-server && uv run pytest -v

setup: models
	cd ai-server && uv sync

backend:
	cd backend && ./gradlew bootRun

frontend:
	cd frontend && npm run dev

stop-ai:
	@pid=$$(lsof -ti:8000); if [ -n "$$pid" ]; then kill $$pid && echo "ai 중지 (pid $$pid)"; else echo "ai 실행 중 아님"; fi

stop-backend:
	@pid=$$(lsof -ti:8080); if [ -n "$$pid" ]; then kill $$pid && echo "backend 중지 (pid $$pid)"; else echo "backend 실행 중 아님"; fi

stop-frontend:
	@pid=$$(lsof -ti:3000); if [ -n "$$pid" ]; then kill $$pid && echo "frontend 중지 (pid $$pid)"; else echo "frontend 실행 중 아님"; fi

start: infra
	@echo "인프라 컨테이너 준비 대기 (8초)..."
	@sleep 8
	@cd ai-server && nohup uv run uvicorn app.main:app --reload --port 8000 > /tmp/rag-ai.log 2>&1 &
	@cd backend && nohup ./gradlew bootRun > /tmp/rag-backend.log 2>&1 &
	@cd frontend && nohup npm run dev > /tmp/rag-frontend.log 2>&1 &
	@echo "ai(8000) / backend(8080) / frontend(3000) 백그라운드 기동."
	@echo "로그: tail -f /tmp/rag-ai.log /tmp/rag-backend.log /tmp/rag-frontend.log"
	@echo "백엔드는 첫 기동 시 Gradle 빌드로 1분 이상 걸릴 수 있습니다."
	@echo "전체 중지: make stop"

stop: stop-ai stop-backend stop-frontend stop-infra
