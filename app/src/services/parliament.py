import pandas as pd
import redis
import logging
import requests

from src.utils.cache import cache_results


class ParliamentService:
    def __init__(self, redis_host="localhost", redis_port=6379):
        logging.info("Initializing ParliamentService")
        self.redis_client = (
            None  # redis.StrictRedis(host=redis_host, port=redis_port, db=0)
        )

        members_url = "https://api.sejm.gov.pl/sejm/term10/MP"
        members_response = requests.get(members_url)

        self.members_df = pd.DataFrame(members_response.json())

        logging.info("ParliamentService initialized successfully")

    @cache_results("get_members")
    def get_members(self):
        """
        Get a list of valid NAMES and IDs that are present in the dataset.
        """
        return self.members_df[["firstLastName", "id"]].set_index("id").to_dict()

    @cache_results("get_id_by_name")
    def get_id_by_name(self, name):
        """
        Get the ID of a parliament member by their name.

        :param name: Name of the parliament member.
        :return: ID of the parliament member or an error message if not found.
        """
        member_id = self.members_df[self.members_df["firstLastName"] == name][
            "id"
        ].values

        if len(member_id) == 0:
            return None

        return member_id[0].item()

    @cache_results("get_member_info")
    def get_member_info(self, id):
        """
        Fetch the most important information about a given member of the Polish parliament.

        :param id: Official ID of the parliament member (as returned by `get_valid_members`).
        :return: Dictionary with member information or an error message if not found.
        """
        member_info = self.members_df[self.members_df["id"] == id].iloc[0].to_dict()
        member_info["image_url"] = f"https://api.sejm.gov.pl/sejm/term10/MP/{id}/photo"

        return member_info


parliament_service = ParliamentService()
