.PHONY: migrate seed ingest-kb test-backend test-frontend test-e2e docker-up docker-down

migrate:
	cd backend && alembic upgrade head

seed:
	cd backend && python scripts/seed_data.py

ingest-kb:
	cd backend && python scripts/ingest_knowledge.py

test-backend:
	cd backend && pytest -v

test-frontend:
	cd frontend && npm test && npm run build

test-e2e:
	cd frontend && npx playwright test

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down
