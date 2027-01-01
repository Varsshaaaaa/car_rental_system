# CarRead


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**id** | **int** |  | 
**make** | **str** |  | 
**model** | **str** |  | 
**year** | **int** |  | 
**daily_rate** | **float** |  | 
**available** | **bool** |  | 

## Example

```python
from car_rental_sdk.models.car_read import CarRead

# TODO update the JSON string below
json = "{}"
# create an instance of CarRead from a JSON string
car_read_instance = CarRead.from_json(json)
# print the JSON string representation of the object
print(CarRead.to_json())

# convert the object into a dict
car_read_dict = car_read_instance.to_dict()
# create an instance of CarRead from a dict
car_read_from_dict = CarRead.from_dict(car_read_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


