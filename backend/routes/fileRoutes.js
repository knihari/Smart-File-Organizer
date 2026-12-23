
const express = require("express");

const {
    getFiles,
    addFile,
    updateFile,
    deleteFile
} = require("../controllers/fileController");

const router = express.Router();

router.get("/", getFiles);
router.post("/", addFile);
router.put("/:id", updateFile);
router.delete("/:id", deleteFile);

module.exports = router;
