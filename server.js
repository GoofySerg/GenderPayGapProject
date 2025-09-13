const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();//using express to create the server
const PORT = 3000;// Define the port for the server

// Middleware to parse JSON request bodies
app.use(express.json());

// Serve static files from the 'website' directory
app.use(express.static(path.join(__dirname, 'website')));

// Route to serve the main HTML file
app.get('/', (req, res) => {
    res.sendFile(path.join(__dirname, 'website', 'index.html'));
});

// Handle form submissions via POST request
app.post('/submit', (req, res) => {
    const { name, country, percentage } = req.body;  // Extract form data from the request body
    const csvPath = path.join(__dirname, 'form.csv');// Define the path to the CSV file

    // Append the form data to the CSV file
    const newRow = `${name},${country},${percentage}\n`;
    fs.appendFile(csvPath, newRow, (err) => {
        if (err) {
            console.error('Failed to save data:', err);
            res.status(500).send('Internal Server Error'); // Respond with an error if writing fails
            return;
        }
        res.status(200).send('Data saved successfully!');// Respond with success if data is saved
    });
});

// Get all form submissions
app.get('/submissions', (req, res) => {
    const csvPath = path.join(__dirname, 'form.csv');

    // Read the CSV file
    fs.readFile(csvPath, 'utf8', (err, data) => {
        if (err) {
            console.error('Error reading CSV:', err);
            res.status(500).send('Internal Server Error');// Respond with an error if reading fails
            return;
        }

        // Convert CSV to JSON format
        const rows = data.trim().split('\n').map(row => {
            const [name, country, percentage] = row.split(',');
            return { name, country, percentage };
        });

        res.json(rows); // Respond with the formatted data in JSON format
    });
});

// Start the server and listen on the specified port
app.listen(PORT, () => {
    console.log(`Server is running at http://localhost:${PORT}`);
});