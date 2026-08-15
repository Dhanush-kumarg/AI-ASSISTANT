const mysql = require('mysql2');

const connection = mysql.createConnection({
  host: 'localhost',
  user: 'root',
  password: 'admin123',  // replace with your MySQL password
  database: 'victor_assistant'
});

connection.connect(err => {
  if (err) throw err;
  console.log("Connected to MySQL database!");
  
  // Query all appointments
  connection.query("SELECT * FROM appointments", (err, results) => {
    if (err) throw err;
    console.log("Appointments:", results);
    connection.end();
  });
});
