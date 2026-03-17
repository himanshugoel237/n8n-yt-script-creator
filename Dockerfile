FROM n8nio/n8n:latest

USER root

# Install Python and pip
RUN apk add --update --no-cache python3 py3-pip && \
    ln -sf python3 /usr/bin/python

# Create a virtual environment and install dependencies natively
RUN python3 -m venv /venv
ENV PATH="/venv/bin:$PATH"
RUN pip install --no-cache-dir youtube-transcript-api

# Copy our custom extractor script into the docker image
COPY yt_shorts_extractor.py /home/node/yt_shorts_extractor.py

# Give execution permissions
RUN chmod +x /home/node/yt_shorts_extractor.py

# Switch back to the n8n user
USER node
