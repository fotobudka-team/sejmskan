import pandas as pd
import redis
from transformers import pipeline
from collections import Counter
import logging
import numpy as np
import re

from src.utils.cache import cache_results


class SpeechAnalysisService:
    def __init__(self, csv_path, redis_host="localhost", redis_port=6379):
        logging.info("Initializing SpeechAnalysisService")
        self.csv_path = csv_path
        self.df = pd.read_csv(csv_path)
        self.redis_client = (
            None  # redis.StrictRedis(host=redis_host, port=redis_port, db=0)
        )
        self.sentiment_model = pipeline(
            "text-classification",
            model="eevvgg/bert-polish-sentiment-politics",
            tokenizer="eevvgg/bert-polish-sentiment-politics",
            return_all_scores=True,
        )
        self.emotion_model = pipeline(
            "text-classification",
            model="bardsai/twitter-emotion-pl-base",
            return_all_scores=True,
        )
        self.stop_words = set(
            pd.read_csv("src/assets/stopwords.txt", header=None)[0].to_list()
        ).union(
            {
                "szanowni",
                "państwo",
                "panie",
                "pani",
                "pan",
                "panie",
                "marszałku",
                "marszałek",
                "wicemarszałek",
                "marszałkini",
                "wicemarszałkini",
                "wysoka",
                "izbo",
                "sali",
                "oklaski",
                "poseł",
                "minister",
                "dziękuję",
                "proszę",
                "pośle",
                "wysokiej",
                "izbie",
                "ministrze",
            }
        )
        logging.info("SpeechAnalysisService initialized successfully")

    @cache_results("analyze_parliament_member")
    def analyze_parliament_member(self, id: int):
        """
        Analyses speeches by a parliament member (identified by {id}).
        """
        all_speeches = self.df[self.df["ID posła"] == id]["Treść wypowiedzi"].to_list()

        name = self.df[self.df["ID posła"] == id]["Imię i nazwisko"].to_list()[0]

        all_speeches = [re.sub(r"\s*\([^)]*\)", "", text) for text in all_speeches]

        # Truncating speeches due to limited context window of language model.
        all_speeches_truncated = [speech[:1024] for speech in all_speeches]

        if not all_speeches:
            logging.warning(f"No speeches found for {id}")
            return {}

        logging.info(f"Running emotion model for ID={id} speeches.")
        emotions_per_speech = self.emotion_model(all_speeches_truncated)
        logging.info(f"Running sentiment model for ID={id} speeches.")
        sentiment_per_speech = self.sentiment_model(all_speeches_truncated)
        emotions_avg = {
            label["label"]: np.mean(
                [speech[i]["score"] for speech in emotions_per_speech]
            ).item()
            for i, label in enumerate(emotions_per_speech[0])
        }
        sentiment_avg = {
            label["label"]: np.mean(
                [speech[i]["score"] for speech in sentiment_per_speech]
            ).item()
            for i, label in enumerate(sentiment_per_speech[0])
        }

        all_speeches_concat = " ".join(all_speeches)
        words = all_speeches_concat.split()
        words = [word.lower() for word in words]
        # for each word, truncate non alphabetic characters
        words = ["".join(filter(str.isalpha, word)) for word in words]
        # remove stop words
        words = [word for word in words if word not in self.stop_words]
        # remove each word of own name
        words = [word for word in words if word not in map(str.lower, name.split())]

        top_words = dict(Counter(words).most_common(100))

        speeches_per_month = (
            self.df[self.df["ID posła"] == id]["Data"]
            .apply(lambda x: x[:7])
            .value_counts()
            .to_dict()
        )

        sorted_speeches_per_month = dict(
            sorted(speeches_per_month.items(), key=lambda x: x[0])
        )

        return {
            "total_speeches": len(all_speeches),
            "avg_words_per_speech": np.mean(
                [len(speech.split()) for speech in all_speeches]
            ).item(),
            "top_words": top_words,
            "speeches_per_month": sorted_speeches_per_month,
            "emotions": emotions_avg,
            "sentiment": sentiment_avg,
        }


speech_analysis_service = SpeechAnalysisService(csv_path="src/assets/inputs.csv")
