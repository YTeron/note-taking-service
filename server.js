const express = require('express');
const { Pool } = require('pg');

const app = express();
app.use(express.json());

const pool = new Pool({
    host: process.env.DB_HOST,
    port: process.env.DB_PORT,
    user: process.env.DB_USER,
    password: process.env.DB_PASSWORD,
    database: process.env.DB_NAME,
});

// Главная страница — проверка в браузере
app.get('/', async (req, res) => {
    try {
        const result = await pool.query('SELECT NOW() AS now, version() AS version');
        const { rows } = await pool.query('SELECT * FROM users ORDER BY id');

        let html = `
      <html>
      <head>
        <title>Docker + Node.js + PostgreSQL</title>
        <style>
          body { font-family: Arial; max-width: 800px; margin: 40px auto; padding: 20px; }
          h1 { color: #336791; }
          table { border-collapse: collapse; width: 100%; margin-top: 20px; }
          th, td { border: 1px solid #ccc; padding: 8px 12px; text-align: left; }
          th { background: #336791; color: white; }
          .ok { color: green; font-weight: bold; }
          .card { background: #f5f5f5; padding: 15px; border-radius: 8px; margin: 10px 0; }
        </style>
      </head>
      <body>
        <h1>✅ Подключение работает!</h1>
        <div class="card">
          <p><span class="ok">DB время:</span> ${result.rows[0].now}</p>
          <p><span class="ok">PostgreSQL:</span> ${result.rows[0].version.split(',')[0]}</p>
        </div>
        <h2>Пользователи из БД:</h2>
        <table>
          <tr><th>ID</th><th>Имя</th><th>Email</th></tr>
          ${rows.map(u => `<tr><td>${u.id}</td><td>${u.name}</td><td>${u.email}</td></tr>`).join('')}
        </table>
        <h2>Добавить пользователя</h2>
        <form method="POST" action="/users">
          <input name="name" placeholder="Имя" required />
          <input name="email" placeholder="Email" required />
          <button type="submit">Добавить</button>
        </form>
      </body>
      </html>
    `;
        res.send(html);
    } catch (err) {
        res.status(500).send(`<h1>Ошибка БД</h1><pre>${err.message}</pre>`);
    }
});

// REST API: список пользователей
app.get('/users', async (req, res) => {
    const { rows } = await pool.query('SELECT * FROM users ORDER BY id');
    res.json(rows);
});

// REST API: добавить пользователя (из формы)
app.post('/users', express.urlencoded({ extended: true }), async (req, res) => {
    const { name, email } = req.body;
    try {
        await pool.query('INSERT INTO users (name, email) VALUES ($1, $2)', [name, email]);
        res.redirect('/');
    } catch (err) {
        res.status(500).send(err.message);
    }
});

const PORT = 3000;
app.listen(PORT, () => {
    console.log(`Сервер запущен: http://localhost:${PORT}`);
});