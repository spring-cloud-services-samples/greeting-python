# Service Registry Node.js sample

![CI](https://github.com/spring-cloud-services-samples/greeting-nodejs/actions/workflows/ci.yml/badge.svg)

Sample Node.js application demonstrating the use of Service Registry in Tanzu Platform for Cloud Foundry.

For information on the Service Registry product in Tanzu Platform for Cloud Foundry, please [see the documentation](https://techdocs.broadcom.com/us/en/vmware-tanzu/spring/spring-cloud-services-for-cloud-foundry/3-3/scs-tanzu/service-registry-index.html).

## Building and Deploying

- Create a Service Registry instance:

```
 cf create-service p.service-registry standard greeter-service-registry
```

- Install dependencies

```
 npm install
```

- Push the `greeter-messages` application:

```
 cd packages/greeter-messages && cf push
```

- Push the `greeter` application:

```
 cd packages/greeter && cf push
```

## Trying It Out

Call `[ROUTE]/hello`, where `[ROUTE]` is the route bound to the `greeter` application, with optional `name` and `salutation` parameters.

```
 $ curl -k greeter.apps.example.cf-app.com/hello?name=John
 Hello, John!
```
