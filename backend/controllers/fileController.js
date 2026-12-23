
const File = require("../models/File");

// GET: Fetch all files from MongoDB
const getFiles = async (req, res) => {
    try {
        const files = await File.find();

        res.status(200).json({
            success: true,
            count: files.length,
            data: files
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
};

// POST: Add a new file to MongoDB
const addFile = async (req, res) => {
    try {
        const { name, path, extension, category, size } = req.body;

        if (!name || !path) {
            return res.status(400).json({
                success: false,
                message: "File name and path are required"
            });
        }

        const newFile = await File.create({
            name,
            path,
            extension,
            category,
            size
        });

        res.status(201).json({
            success: true,
            message: "File added successfully",
            data: newFile
        });
    } catch (error) {
        res.status(500).json({
            success: false,
            message: error.message
        });
    }
};

// PUT: Update a file
const updateFile = async (req, res) => {
    try {
        const updatedFile = await File.findByIdAndUpdate(
            req.params.id,
            req.body,
            { new: true, runValidators: true }
        );

        if (!updatedFile) {
            return res.status(404).json({
                success: false,
                message: "File not found"
            });
        }

        res.status(200).json({
            success: true,
            message: "File updated successfully",
            data: updatedFile
        });
    } catch (error) {
        res.status(400).json({
            success: false,
            message: error.message
        });
    }
};

// DELETE: Delete a file record
const deleteFile = async (req, res) => {
    try {
        const deletedFile = await File.findByIdAndDelete(
            req.params.id
        );

        if (!deletedFile) {
            return res.status(404).json({
                success: false,
                message: "File not found"
            });
        }

        res.status(200).json({
            success: true,
            message: "File record deleted successfully",
            data: deletedFile
        });
    } catch (error) {
        res.status(400).json({
            success: false,
            message: error.message
        });
    }
};

module.exports = {
    getFiles,
    addFile,
    updateFile,
    deleteFile
};
