"""Custom ORM to list serializer"""

import logging

log = logging.getLogger(__name__)


class Serializer:

    def __init__(self, raw_data, base_object, as_list=False):
        """
        Initialize the class
        :param raw_data: ORM - raw data to be serialized
        :param base_object: ORM - Parent of the multi layer ORM objects
        :param as_list: Boolean
        """
        self.raw_data = raw_data
        self.base_object = base_object
        self.as_list = as_list

    def multiLayerSerializer(self):
        """Serialize multi layered ORM objects"""
        if self.as_list:
            first_object = self.raw_data[0]
            base_index = None
            base_object_name = None
            other_indexes = [i for i in range(len(first_object))]
            serialized = []

            if len(first_object) > 1:
                for index, datum in enumerate(first_object):
                    if type(datum) == self.base_object:
                        base_index = index
                        other_indexes.remove(base_index)
                        base_object_name = datum.get_name(plural=True)

            for i in self.raw_data:
                base_object = self.singleSerializer(i[base_index], as_list=self.as_list)
                for indx in other_indexes:
                    if i[indx] is not None:
                        temp = self.singleSerializer(i[indx], foreign_call=True, as_list=False)
                        if isinstance(i[indx], (str, int, float, bool)):
                            key = i._fields[indx] if hasattr(i, '_fields') else str(indx)
                            base_object[key] = temp
                        else:
                            base_object[i[indx].get_name()] = temp
                serialized.append(base_object)
            serialized = {
                base_object_name: serialized
            }
        else:
            base_index = None
            base_object_name = None
            other_indexes = [i for i in range(len(self.raw_data))]
            serialized = None

            for index, datum in enumerate(self.raw_data):
                if type(datum) == self.base_object:
                    base_index = index
                    other_indexes.remove(base_index)
                    base_object_name = datum.get_name()

            base_object = self.singleSerializer(self.raw_data[base_index], as_list=self.as_list)
            for indx in other_indexes:
                if self.raw_data[indx] is not None:
                    temp = self.singleSerializer(self.raw_data[indx], foreign_call=True)
                    if isinstance(self.raw_data[indx], (str, int, float, bool)):
                        key = self.raw_data._fields[indx] if hasattr(self.raw_data, '_fields') else str(indx)
                        base_object[base_object_name][key] = temp
                    else:
                        base_object[base_object_name][self.raw_data[indx].get_name()] = temp
            serialized = base_object

        return serialized

    def oneLayerSerializer(self, data):
        """Serialize the ORM objects without foreign keys"""
        serialized = []
        for datum in data:
            serialized.append(self.singleSerializer(datum, as_list=self.as_list))
        serialized = {
            data[0].get_name(plural=True): serialized
        }
        return serialized

    @staticmethod
    def singleSerializer(data, as_list=False, foreign_call=False):
        """
        Serialize a single object.
        :param data: ORM
        :param as_list: BOOLEAN - if you want list serialization
        :param foreign_call: BOOLEAN - if the object is a foreign key reference
        :return: dict
        """
        if isinstance(data, (str, int, float, bool)):
            return data

        serialized = None
        if as_list:
            serialized = data.serialize_list()
        if foreign_call:
            serialized = data.serialize_fKeys()
        if not as_list and not foreign_call:
            serialized = data.serialize_single()
            serialized = {
                data.get_name(): serialized
            }

        return serialized

    def serialize(self):
        if type(self.raw_data) is self.base_object:
            return self.singleSerializer(self.raw_data)
        elif len(self.raw_data) > 0:
            if type(self.raw_data[0]) is self.base_object and type(self.raw_data) == list:
                return self.oneLayerSerializer(self.raw_data)
            else:
                return self.multiLayerSerializer()
        else:
            return
