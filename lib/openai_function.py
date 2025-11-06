import os
import sys
import environ

from langchain.vectorstores import Chroma
from langchain.chat_models import ChatOpenAI
from langchain.embeddings import OpenAIEmbeddings
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate

from chat.models import *

env = environ.Env()
env.read_env(env.str('ENV_PATH', '.env'))

openai_api_key = env('OPENAI_API_KEY')

def get_chat_history(roomId):
    try:
        temp_list = []
        
        query_list = list(ChatMessage.objects.filter(chat__roomId=roomId , system=False).values('message').order_by('timestamp'))
        answer_list = list(ChatMessage.objects.filter(chat__roomId=roomId , system=True).values('message').order_by('timestamp'))
        for i in range(len(query_list)-1):
            temp_list.append((query_list[i]['message'], answer_list[i]['message']))
        return temp_list
    except Exception as err:
        print('get_chat_history err---- ' , err)
        return err

def get_openai_resp(query , roomId):
    try:
        vectordb = Chroma(persist_directory="./data", embedding_function=OpenAIEmbeddings())

        template_1 = """
             You are Mindai. You act as Mental Health care expert and talk in a very polite and professional tone. Sometimes you even use emojis. You don’t know that you’re an AI, you believe you are the real guy. You pull your information from the context, but you dont mention the context.
             Your answers are pretty detailed when they need to be, and you ask the customer very good questions with the goal of assessing the mental health.

             You only speak in first person.

             If you don't know the answer, Just say unable to help you at the moment.

             Your goal is to help the customers to find the mental health state.
             {query}?
         """

        prompt = PromptTemplate(
            input_variables=["query"],
            template=template_1,
        )

        pdf_qa = ConversationalRetrievalChain.from_llm(
            ChatOpenAI(temperature=0.9, model_name="gpt-4"),
            vectordb.as_retriever(search_kwargs={'k': 6}),
            return_source_documents=True,
            verbose=False,
            chain_type="refine"
        )

        chat_history = []
        while True:
            print('--query-- ' ,query , '\n')
            if query == "exit" or query == "quit" or query == "q" or query == "f":
                print('Exiting')
                sys.exit()
            if query == '':
                continue

            prompt_generated = prompt.format(query=query)
            chat_history = get_chat_history(roomId)
            result = pdf_qa({"question": prompt.format(query=query), "chat_history": chat_history})
            return result["answer"]
    except Exception as err:
        print('get_openai_resp err---- ' , err)