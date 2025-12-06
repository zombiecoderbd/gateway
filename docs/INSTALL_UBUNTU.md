# Ubuntu/Linux Installation Guide for ZombieCoder Gateway

This guide will help you set up and run the ZombieCoder Gateway on an Ubuntu or Debian-based Linux system.

## Prerequisites

Update your system and install basic tools:

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl build-essential python3 python3-venv python3-pip
```

You also need Node.js. We recommend using NodeSource or NVM:

```bash
# Using NodeSource for Node.js 20
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs
```

## Installation Steps

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/zombiecoderbd/gateway.git
    cd gateway
    ```

2.  **Install Frontend/Gateway Dependencies**
    ```bash
    npm install
    # or
    yarn install
    ```

3.  **Setup Python Environment**
    ```bash
    python3 -m venv gateway_env
    source gateway_env/bin/activate
    ```

4.  **Install Python Dependencies**
    ```bash
    pip install --upgrade pip
    pip install -r requirements.txt
    ```
    *For Local LLM support:*
    ```bash
    pip install -r requirements-llamacpp.txt
    ```

## Configuration

1.  Create a `.env` file:
    ```bash
    cp .env.example .env
    # Edit .env with your favorite editor
    nano .env
    ```

## Running the Application

1.  **Start the Gateway Server**
    ```bash
    npm run dev
    ```

2.  **Production Build (Optional)**
    ```bash
    npm run build
    npm start
    ```

## Docker Deployment (Alternative)

If you prefer using Docker:

1.  Ensure Docker and Docker Compose are installed.
2.  Run:
    ```bash
    docker-compose up -d --build
    ```

## Troubleshooting

*   **Port conflicts**: Check if port 3000 or 8000 is already in use (`sudo lsof -i :3000`).
*   **Permission denied**: Use `sudo` carefuly, or fix ownership of your directory (`chown -R $USER:$USER .`).
