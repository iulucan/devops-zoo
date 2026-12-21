FROM busybox:1.37.0
WORKDIR /site
COPY index.html ./index.html
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["httpd"]
CMD ["-f", "-p", "8080", "-h", "/site"]
