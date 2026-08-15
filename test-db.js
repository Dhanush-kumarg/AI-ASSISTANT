const mysql = require('mysql2');

const connection = mysql.createConnection({
  host: 'localhost',
  user: 'root',             // your MySQL username
  password: 'admin123',// your MySQL password
  database: 'victor_assistant'
});

connection.connect((err) => {
  if (err) {
    console.error('Database connection failed:', err.message);
    return;
  }
  console.log('Connected to MySQL database!');

  connection.query('SHOW TABLES', (err, results) => {
    if (err) throw err;
    console.log('Tables in database:', results);
    connection.end();
  });
});
