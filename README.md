<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>cootUP</title>
  <script src="https://telegram.org/js/telegram-web-app.js"></script>
  <style>
    body { font-family: system-ui, sans-serif; padding: 16px; margin: 0; }
    .hidden { display: none; }
    button { width: 100%; padding: 12px; margin: 8px 0; font-size: 16px; cursor: pointer; }
  </style>
</head>
<body>
  <div id="startScreen">
    <h3>cootUP</h3>
    <button id="playBtn" type="button">Играть</button>
  </div>

  <div id="gameScreen" class="hidden">
    <p>Баланс: <span id="score">0</span> | Уровень: <span id="lvl">1</span></p>
    <button id="upgradeBtn" type="button">Апгрейд (цена: <span id="cost">10</span>)</button>
    <button id="rocketBtn" type="button">Ракета</button>
  </div>

  <script>
    const tg = window.Telegram && window.Telegram.WebApp;
    if (tg) {
      tg.ready();
      tg.expand();
    }

    let score = Number(localStorage.getItem("cootup_score") || 0);
    let lvl = Number(localStorage.getItem("cootup_lvl") || 1);
    let rocketCooldown = 0;

    const startScreen = document.getElementById("startScreen");
    const gameScreen = document.getElementById("gameScreen");
    const scoreEl = document.getElementById("score");
    const lvlEl = document.getElementById("lvl");
    const costEl = document.getElementById("cost");
    const rocketBtn = document.getElementById("rocketBtn");

    function upgradeCost() {
      return lvl * 10;
    }

    function save() {
      localStorage.setItem("cootup_score", String(score));
      localStorage.setItem("cootup_lvl", String(lvl));
    }

    function render() {
      scoreEl.textContent = score;
      lvlEl.textContent = lvl;
      costEl.textContent = upgradeCost();
      rocketBtn.textContent = rocketCooldown > 0 ? `Ракета (${rocketCooldown}с)` : "Ракета";
      rocketBtn.disabled = rocketCooldown > 0;
    }

    document.getElementById("playBtn").addEventListener("click", () => {
      startScreen.classList.add("hidden");
      gameScreen.classList.remove("hidden");
      render();
    });

    document.getElementById("upgradeBtn").addEventListener("click", () => {
      const cost = upgradeCost();
      if (score < cost) return;
      score -= cost;
      lvl += 1;
      save();
      render();
    });

    rocketBtn.addEventListener("click", () => {
      if (rocketCooldown > 0) return;
      score += 50 * lvl;
      rocketCooldown = 5;
      save();
      render();
      const timer = setInterval(() => {
        rocketCooldown -= 1;
        if (rocketCooldown <= 0) {
          rocketCooldown = 0;
          clearInterval(timer);
        }
        render();
      }, 1000);
    });

    setInterval(() => {
      if (!gameScreen.classList.contains("hidden")) {
        score += lvl;
        save();
        render();
      }
    }, 1000);
  </script>
</body>
</html>
