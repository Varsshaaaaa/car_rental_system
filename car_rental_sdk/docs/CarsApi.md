# car_rental_sdk.CarsApi

All URIs are relative to *http://localhost:8000*

Method | HTTP request | Description
------------- | ------------- | -------------
[**add_car_cars_post**](CarsApi.md#add_car_cars_post) | **POST** /cars/ | Add a new car
[**get_car_cars_car_id_get**](CarsApi.md#get_car_cars_car_id_get) | **GET** /cars/{car_id} | Retrieve car details
[**list_available_cars_cars_get**](CarsApi.md#list_available_cars_cars_get) | **GET** /cars/ | Retrieve all available cars
[**rent_car_cars_car_id_rent_post**](CarsApi.md#rent_car_cars_car_id_rent_post) | **POST** /cars/{car_id}/rent | Rent a car for a period


# **add_car_cars_post**
> CarRead add_car_cars_post(car_create)

Add a new car

### Example


```python
import car_rental_sdk
from car_rental_sdk.models.car_create import CarCreate
from car_rental_sdk.models.car_read import CarRead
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
    api_instance = car_rental_sdk.CarsApi(api_client)
    car_create = car_rental_sdk.CarCreate() # CarCreate | 

    try:
        # Add a new car
        api_response = api_instance.add_car_cars_post(car_create)
        print("The response of CarsApi->add_car_cars_post:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling CarsApi->add_car_cars_post: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **car_create** | [**CarCreate**](CarCreate.md)|  | 

### Return type

[**CarRead**](CarRead.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**201** | Successful Response |  -  |
**422** | Unprocessable Content |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **get_car_cars_car_id_get**
> CarRead get_car_cars_car_id_get(car_id)

Retrieve car details

### Example


```python
import car_rental_sdk
from car_rental_sdk.models.car_read import CarRead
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
    api_instance = car_rental_sdk.CarsApi(api_client)
    car_id = 56 # int | 

    try:
        # Retrieve car details
        api_response = api_instance.get_car_cars_car_id_get(car_id)
        print("The response of CarsApi->get_car_cars_car_id_get:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling CarsApi->get_car_cars_car_id_get: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **car_id** | **int**|  | 

### Return type

[**CarRead**](CarRead.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful Response |  -  |
**404** | Not Found |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **list_available_cars_cars_get**
> List[CarRead] list_available_cars_cars_get(start_date=start_date, end_date=end_date)

Retrieve all available cars

### Example


```python
import car_rental_sdk
from car_rental_sdk.models.car_read import CarRead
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
    api_instance = car_rental_sdk.CarsApi(api_client)
    start_date = '2013-10-20T19:20:30+01:00' # datetime | Availability window start. Defaults to now. (optional)
    end_date = '2013-10-20T19:20:30+01:00' # datetime | Availability window end. Defaults to start + 1 day. (optional)

    try:
        # Retrieve all available cars
        api_response = api_instance.list_available_cars_cars_get(start_date=start_date, end_date=end_date)
        print("The response of CarsApi->list_available_cars_cars_get:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling CarsApi->list_available_cars_cars_get: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **start_date** | **datetime**| Availability window start. Defaults to now. | [optional] 
 **end_date** | **datetime**| Availability window end. Defaults to start + 1 day. | [optional] 

### Return type

[**List[CarRead]**](CarRead.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Successful Response |  -  |
**400** | Bad Request |  -  |
**422** | Validation Error |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

# **rent_car_cars_car_id_rent_post**
> RentalRead rent_car_cars_car_id_rent_post(car_id, rental_create)

Rent a car for a period

### Example


```python
import car_rental_sdk
from car_rental_sdk.models.rental_create import RentalCreate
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
    api_instance = car_rental_sdk.CarsApi(api_client)
    car_id = 56 # int | 
    rental_create = car_rental_sdk.RentalCreate() # RentalCreate | 

    try:
        # Rent a car for a period
        api_response = api_instance.rent_car_cars_car_id_rent_post(car_id, rental_create)
        print("The response of CarsApi->rent_car_cars_car_id_rent_post:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling CarsApi->rent_car_cars_car_id_rent_post: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **car_id** | **int**|  | 
 **rental_create** | [**RentalCreate**](RentalCreate.md)|  | 

### Return type

[**RentalRead**](RentalRead.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: application/json
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**201** | Successful Response |  -  |
**400** | Bad Request |  -  |
**404** | Not Found |  -  |
**409** | Conflict |  -  |
**422** | Unprocessable Content |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

