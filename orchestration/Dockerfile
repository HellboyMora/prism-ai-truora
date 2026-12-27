FROM n8nio/n8n:2.50.20
COPY --chown=node:node bootstrap.cjs prism.json /opt/prism/
USER node
ENTRYPOINT ["tini","--","node","/opt/prism/bootstrap.cjs"]
