import os
import pandas as pd
import redis
from transformers import pipeline
from collections import Counter
import logging

from src.utils.cache import cache_results


class SpeechAnalysisService:
    def __init__(self, csv_path, redis_host="redis", redis_port=6379):
        logging.info("Initializing SpeechAnalysisService")
        self.csv_path = csv_path
        self.df = pd.read_csv(csv_path)
        self.redis_client = redis.StrictRedis(host=redis_host, port=redis_port, db=0)
        self.emotion_model = pipeline(
            "text-classification",
            model="eevvgg/bert-polish-sentiment-politics",
            tokenizer="eevvgg/bert-polish-sentiment-politics",
            return_all_scores=True,
        )
        logging.info("SpeechAnalysisService initialized successfully")

    @cache_results("general_stats")
    def get_general_stats(self, member_name):
        logging.info(f"Fetching general stats for member: {member_name}")
        member_df = self.df[self.df["Imię i nazwisko"] == member_name]
        stats = {
            "total_speeches": member_df.shape[0],
            "speech_frequency": member_df["Data"].value_counts().sort_index().to_dict(),
            "average_speech_length": member_df["Treść wypowiedzi"].apply(len).mean(),
            "most_common_words": self.get_most_common_words(
                member_df["Treść wypowiedzi"]
            ),
        }
        logging.info(f"General stats for {member_name}: {stats}")
        return stats

    @cache_results("emotion_stats")
    def get_emotion_stats(self, member_name):
        logging.info(f"Fetching emotion stats for member: {member_name}")
        member_df = self.df[self.df["Imię i nazwisko"] == member_name]
        emotions = self.detect_emotions(member_df["Treść wypowiedzi"].to_list())
        return emotions

    @cache_results("most_common_words")
    def get_most_common_words(self, speeches, n=50):
        logging.info(f"Calculating most common words in speeches")
        words = " ".join(speeches).split()
        common_words = Counter(words).most_common(n)
        stopwords = set(
            pd.read_csv(
                os.path.join(
                    os.path.abspath(os.getcwd()), "src", "assets", "stopwords.txt"
                ),
                header=None,
            )[0].to_list()
        )
        filtered_words = [word for word in words if word.lower() not in stopwords]
        common_words = Counter(filtered_words).most_common(n)
        logging.info(f"Most common words: {common_words}")
        return dict(common_words)

    def detect_emotions(self, texts):
        """
        Detect emotions in a given text using a pre-trained transformer model.
        :param text: str, the text to analyze
        :return: list of emotions with scores
        """
        logging.info("Detecting emotions in text")

        emotions = self.emotion_model([text[:512] for text in texts])
        return emotions
