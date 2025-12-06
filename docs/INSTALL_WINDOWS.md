# Windows Installation Guide for ZombieCoder Gateway

This guide will help you set up and run the ZombieCoder Gateway on a Windows machine.

## Prerequisites

Before starting, ensure you have the following installed:

1.  **Git**: [Download Git for Windows](https://git-scm.com/download/win)
2.  **Node.js (LTS)**: [Download Node.js](https://nodejs.org/) (Version 18+ recommended)
3.  **Python**: [Download Python](https://www.python.org/downloads/windows/) (Version 3.10+ recommended)
    *   *Important*: Check "Add Python to PATH" during installation.
4.  **Visual Studio Build Tools**: Required for compiling some dependencies (like `llama-cpp-python`).
    *   Download from [Visual Studio Downloads](https://visualstudio.microsoft.com/visual-cpp-build-tools/).
    *   Select "Desktop development with C++".

## Installation Steps

1.  **Clone the Repository**
    Open PowerShell or Command Prompt and run:
    ```bash
    git clone https://github.com/zombiecoderbd/gateway.git
    cd gateway
    ```

2.  **Install Frontend/Gateway Dependencies**
    ```bash
    npm install
    # or if you use yarn
    yarn install
    ```

3.  **Setup Python Environment**
    It is recommended to use a virtual environment.
    ```bash
    python -m venv gateway_env
    .\gateway_env\Scripts\Activate.ps1
    ```

4.  **Install Python Dependencies**
    ```bash
    pip install -r requirements.txt
    ```
    *If you plan to use local LLMs:*
    ```bash
    pip install -r requirements-llamacpp.txt
    ```
    *Note: Installing `llama-cpp-python` on Windows may require setting specific environment variables if you want GPU acceleration (CUDA).*

## Configuration

1.  Copy the example environment file (if available) or create a `.env` file in the root directory.
2.  Configure your database connection and other API keys in `.env`.

## Running the Application

1.  **Start the Gateway Server**
    ```bash
    npm run dev
    ```
    The server will typically start on `http://localhost:3000` (or the port defined in your config).

2.  **Start Python Services (if applicable)**
    Ensure your virtual environment is active:
    ```bash
    python -m src.services.your_service_entry_point
    ```
    *(Refer to `package.json` scripts or specific service documentation for exact commands)*

## Troubleshooting

*   **Node-gyp errors**: Ensure Visual Studio Build Tools are installed.
*   **Python not found**: Verify Python is in your system PATH.
*   **Permission errors**: Run PowerShell as Administrator.
