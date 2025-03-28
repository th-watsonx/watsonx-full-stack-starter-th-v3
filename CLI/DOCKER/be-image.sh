source ../../.env
echo $BE_TAG
echo $REPOSITORY
echo $BE_BUILD_PATH

podman buildx build --platform linux/amd64 -t $BE_TAG $BE_BUILD_PATH
podman tag $BE_TAG $REPOSITORY:$BE_TAG
podman push $REPOSITORY:$BE_TAG