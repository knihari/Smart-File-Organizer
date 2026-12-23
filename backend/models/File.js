
const mongoose = require("mongoose");

const fileSchema = new mongoose.Schema(
    {
        name: {
            type: String,
            required: true
        },

        path: {
            type: String,
            required: true
        },

        extension: {
            type: String,
            default: ""
        },

        category: {
            type: String,
            default: "Other"
        },

        size: {
            type: Number,
            default: 0
        }
    },
    {
        timestamps: true
    }
);

const File = mongoose.model("File", fileSchema);

module.exports = File;
