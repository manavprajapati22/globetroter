const { spawn, execSync } = require("child_process");
const path = require("path");
const fs = require("fs");

function findPython() {
  const candidates = [
    "python",
    "py",
    "python3",
    path.join(process.env.LOCALAPPDATA || "", "Programs", "Python", "Python312", "python.exe"),
    path.join(process.env.LOCALAPPDATA || "", "Programs", "Python", "Python313", "python.exe"),
    path.join(process.env.LOCALAPPDATA || "", "Programs", "Python", "Python311", "python.exe"),
    "C:\\Program Files\\Python312\\python.exe",
    "C:\\Program Files\\Python313\\python.exe",
    "C:\\Program Files\\Python311\\python.exe"
  ];

  for (const cmd of candidates) {
    if (cmd.includes("\\") && !fs.existsSync(cmd)) {
      continue;
    }
    try {
      execSync(`"${cmd}" --version`, { stdio: "ignore" });
      return cmd;
    } catch {
      // ignore
    }
  }
  return null;
}

const pythonCmd = findPython();
if (!pythonCmd) {
  console.error("Error: Python executable could not be found. Please ensure Python 3.10+ is installed.");
  process.exit(1);
}

const userArgs = process.argv.slice(2);
const argsToRun = userArgs.length > 0 ? userArgs : [path.join(__dirname, "run.py")];

const child = spawn(pythonCmd, argsToRun, {
  stdio: "inherit",
  shell: false,
  windowsVerbatimArguments: false,
  env: {
    ...process.env,
    PYTHONUNBUFFERED: "1"
  }
});

child.on("close", (code) => {
  process.exit(code ?? 0);
});

process.on("SIGINT", () => {
  child.kill("SIGINT");
});

process.on("SIGTERM", () => {
  child.kill("SIGTERM");
});
