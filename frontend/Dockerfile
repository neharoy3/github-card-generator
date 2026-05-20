FROM nginx:alpine

# Copy the frontend file
COPY index.html /usr/share/nginx/html/index.template.html

# Default backend URL (can be overridden via docker-compose)
ENV BACKEND_URL=http://localhost:8080

# Use a custom entrypoint script to substitute the backend URL
# We use 'cat' and 'sed' or 'envsubst' to replace the string
CMD ["/bin/sh", "-c", "envsubst '${BACKEND_URL}' < /usr/share/nginx/html/index.template.html > /usr/share/nginx/html/index.html && nginx -g 'daemon off;'"]
