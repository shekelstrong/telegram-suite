"""docker_deploy: генерация Docker + GitHub Actions для деплоя aiogram-бота."""

from pathlib import Path
from typing import Optional


async def run(
    name: str,
    vps_host: str,
    vps_user: str = "root",
    vps_path: str = None,
) -> dict:
    """Генерирует GitHub Actions workflow для деплоя.

    Args:
        name: Имя бота.
        vps_host: IP или hostname VPS.
        vps_user: SSH user.
        vps_path: Путь на VPS (по умолчанию /root/Projects/<name>).

    Returns:
        Словарь с workflow + инструкцией.
    """
    vps_path = vps_path or f"/root/Projects/{name}"

    workflow = f"""name: Deploy {name}

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to VPS
        uses: appleboy/ssh-action@v1
        with:
          host: ${{{{ secrets.VPS_HOST }}}}
          username: ${{{{ secrets.VPS_USER }}}}
          key: ${{{{ secrets.VPS_SSH_KEY }}}}
          script: |
            cd {vps_path}
            git pull origin main
            docker compose up -d --build
            docker compose logs --tail=20
"""

    setup_script = f"""#!/bin/bash
# Одноразовая настройка VPS для деплоя {name}

set -e

sudo apt update
sudo apt install -y docker.io docker-compose-v2 git

# Клонировать репо
sudo -u {vps_user} git clone git@github.com:shekelstrong/{name}.git {vps_path}
cd {vps_path}

# Скопировать .env (заполни вручную)
cp .env.example .env
echo "⚠️  Заполни .env: nano .env"
"""

    return {
        "workflow_path": ".github/workflows/deploy.yml",
        "workflow_content": workflow,
        "vps_setup_script": setup_script,
        "github_secrets_needed": ["VPS_HOST", "VPS_USER", "VPS_SSH_KEY"],
        "vps_path": vps_path,
        "instructions": [
            f"1. Добавь секреты в GitHub: VPS_HOST={vps_host}, VPS_USER={vps_user}, VPS_SSH_KEY=<твой SSH private key>",
            f"2. Положи .github/workflows/deploy.yml в репо",
            f"3. На VPS запусти setup-скрипт (один раз)",
            f"4. Заполни .env на VPS",
            f"5. Push в main → автодеплой через GitHub Actions",
        ],
    }
