from abc import abstractmethod


class ModelBuilder:
    """ Custom Base class for building DB Models """

    @abstractmethod
    def get_name(self, plural=False) -> str:
        return ''

    @abstractmethod
    def serialize_list(self) -> dict:
        """Return object data in easily serializable format for list objects"""
        return {}

    @abstractmethod
    def serialize_fKeys(self) -> dict:
        """Return object data in easily serializable format for foreign access data"""
        return {}

    @abstractmethod
    def serialize_single(self) -> dict:
        """Return object data in easily serializable format for detailed list"""
        return {}
