# Use a slim Python 3.12 image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install uv for fast dependency management
RUN pip install --no-cache-dir uv

# Copy requirements file
COPY requirements.txt .

# Install dependencies using uv
# --system flag is used because we are in a container environment
RUN uv pip install --system --no-cache -r requirements.txt

# Copy the rest of the backend source code
COPY . .

# Create the directory for static cards if it doesn't exist
RUN mkdir -p static/cards

# Expose the port FastAPI runs on
EXPOSE 8080

# Command to run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
