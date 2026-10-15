```
  # 1. Склонуй шаблон
    git clone https://github.com/АВТОР/шаблон.git моє-імʼя-проєкту
    cd моє-імʼя-проєкту
  
  # 2. Видали прив'язку до чужого репозиторію
    git remote remove origin
  
  # 3. Підключи свій новий порожній репозиторій
    git remote add origin https://github.com/ТВІЙ_НІК/твій-новий-репозиторій.git
  
  # 4. Перевір
    git remote -v
  
  # 5. Запуш у свій репозиторій
    git branch -M main
    git push -u origin main
```

Потрібно видалити pyproject.toml, src/ ul.lock для того щоб створити новий проект

uv init . - це створе у папці enviroment for development yours own project
