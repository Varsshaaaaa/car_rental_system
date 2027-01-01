# RentalRead


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **int** |  | 
**car_id** | **int** |  | 
**user_name** | **str** |  | 
**start_date** | **datetime** |  | 
**end_date** | **datetime** |  | 
**rental_date** | **datetime** |  | 

## Example

```python
from car_rental_sdk.models.rental_read import RentalRead

# TODO update the JSON string below
json = "{}"
# create an instance of RentalRead from a JSON string
rental_read_instance = RentalRead.from_json(json)
# print the JSON string representation of the object
print(RentalRead.to_json())

# convert the object into a dict
rental_read_dict = rental_read_instance.to_dict()
# create an instance of RentalRead from a dict
rental_read_from_dict = RentalRead.from_dict(rental_read_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


