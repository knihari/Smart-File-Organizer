const connectDB = require("./config/db");
const express = require("express");
const cors = require("cors");
require("dotenv").config();

const fileRoutes = require("./routes/fileRoutes");
const { notFound, errorHandler } =
    require("./middleware/errorMiddleware");

const app = express();

app.use(cors());
app.use(express.json());

app.get("/", (req, res) => {
    res.send("Smart File Organizer Backend is Running!");
});

app.get("/api/health", (req, res) => {
    res.status(200).json({
        success: true,
        message: "Backend is working successfully!"
    });
});

app.use("/api/files", fileRoutes);

// Error handling
app.use(notFound);
app.use(errorHandler);

const PORT = process.env.PORT || 5000;
connectDB();
app.listen(PORT, () => {
    console.log(`Backend server running at http://localhost:${PORT}`);
});
