# Comandos para el backend CDT con Docker (guía práctica Docker).
# Uso diario: make stop (fin del día), make start (inicio del día).

GREEN = \033[0;32m
YELLOW = \033[0;33m
NC = \033[0m

.PHONY: up down stop start restart show-urls app shell db logs

up:
	@echo -e '$(GREEN)=> Iniciando stack (app + PostgreSQL)$(NC)'
	docker compose up -d --build
	@$(MAKE) show-urls

down:
	@echo -e '$(YELLOW)=> Deteniendo contenedores (volúmenes se conservan)$(NC)'
	docker compose down

stop:
	@echo -e '$(YELLOW)=> Deteniendo contenedores (ideal para fin del día)$(NC)'
	docker compose stop
	@echo -e '$(GREEN)=> Mañana: make start$(NC)'

start:
	@echo -e '$(GREEN)=> Iniciando contenedores existentes$(NC)'
	docker compose start
	@$(MAKE) show-urls

restart:
	docker compose restart
	@$(MAKE) show-urls

show-urls:
	@echo ''; echo -e '$(GREEN)=> Acceso:$(NC)'; \
	echo -e '   API:       http://localhost:8000'; \
	echo -e '   Docs:      http://localhost:8000/docs'; \
	echo -e '   Health:    http://localhost:8000/health'; \
	echo -e '   PostgreSQL: localhost:5432 (usuario postgres, BD cdt_biometria)'; echo ''

# Entrar al contenedor de la app.
app:
	docker compose exec app bash

# Alias para shell.
shell: app

# Acceder a PostgreSQL.
db:
	docker compose exec db psql -U postgres -d cdt_biometria

# Ver logs.
logs:
	docker compose logs -f app

%:
	@:
