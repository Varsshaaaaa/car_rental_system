# car_rental_sdk.RentalsApi

All URIs are relative to *http://localhost:8000*

Method | HTTP request | Description
------------- | ------------- | -------------
[**cancel_rental_rentals_rental_id_delete**](RentalsApi.md#cancel_rental_rentals_rental_id_delete) | **DELETE** /rentals/{rental_id} | Cancel an active rental
[**list_rentals_rentals_get**](RentalsApi.md#list_rentals_rentals_get) | **GET** /rentals/ | List rentals


# **cancel_rental_rentals_rental_id_delete**
> cancel_rental_rentals_rental_id_delete(rental_id)

Cancel an active rental

### Example


```python
import car_rental_sdk
from car_rental_sdk.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to http://localhost:8000
# See configuration.py for a list of all supported configuration parameters.
configuration = car_rental_sdk.Configuration(
    host = "http://localhost:8000"
)


# Enter a context with an instance of the API client
with car_rental_sdk.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = car_rental_sdk.RentalsApi(api_client)
    rental_id = 56 # int | 

    try:
        # Cancel an active rental
        api_instance.cancel_rental_rentals_rental_id_delete(rental_id)
    except Exception as e:
        print("Exception when calling RentalsApi->cancel_rental_rentals_rental_id_delete: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **rental_id** | **int**|  | 

### Return type

void (empty response body)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**204** | Successful Response |  -  |
**404** | Not Found |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_rentals_rentals_get**
> List[RentalRead] list_rentals_rentals_get()

List rentals

### Example


```python
import car_rental_sdk
from car_rental_sdk.models.rental_read import RentalRead
from car_rental_sdk.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to http://localhost:8000
# See configuration.py for a list of all supported configuration parameters.
configuration = car_rental_sdk.Configuration(
    host = "http://localhost:8000"
)


# Enter a context with an instance of the API client
with car_rental_sdk.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = car_rental_sdk.RentalsApi(api_client)

    try:
        # List rentals
        api_response = api_instance.list_rentals_rentals_get()
        print("The response of RentalsApi->list_rentals_rentals_get:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling RentalsApi->list_rentals_rentals_get: %s\n" % e)
```



### Parameters

This endpoint does not need any parameter.

### Return type

[**List[RentalRead]**](RentalRead.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful Response |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

