from geopy import distance


def value_of_points(point, poi, rank):
    #get distance
    dis= distance.geodesic(point, poi).m
    #min value as noone will be located directly in a sight
    if dis < 25:
        dis=25
    #max value as then buildings and tings might interfere
    if dis >300:
        return 0
    #simple evaluation formula, which should work good for our use case but to be tested
    value=rank/dis

    return value
# if __name__ == "__main__":
#     point = (52.52183056423544, 13.4081963932477)
#     poi = (52.520888105231364, 13.409462330002967)
#     rank=9
#     print(value_of_points(point, poi, rank))




