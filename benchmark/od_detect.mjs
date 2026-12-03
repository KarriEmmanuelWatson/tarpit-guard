// Prints obfuscation-detector's raw detections for one file as JSON.
import fs from "fs";
import { detectObfuscation } from "obfuscation-detector";
console.log(JSON.stringify(detectObfuscation(fs.readFileSync(process.argv[2], "utf8"))));
