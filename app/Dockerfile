# Use the official Python image from the Docker Hub
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install the dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY src ./src

# Set environment variables for Flask
ENV FLASK_APP=src/app.py
ENV FLASK_ENV=development
ENV PYTHONPATH=/app

# Expose the port the app runs on
EXPOSE 3333

# Define the command to run the application
CMD ["flask", "run", "--host=0.0.0.0", "--port=3333"]