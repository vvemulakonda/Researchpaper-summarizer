import openai
import os
from typing import List, Dict
import json

class RAGEngine:
    def __init__(self, model_name: str = "gpt-4"):
        self.model_name = model_name
        
        # Check if using Azure OpenAI
        azure_endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        azure_api_key = os.getenv('AZURE_OPENAI_API_KEY')
        
        if azure_endpoint and azure_api_key:
            # Use Azure OpenAI
            self.client = openai.AzureOpenAI(
                azure_endpoint=azure_endpoint,
                api_key=azure_api_key,
                api_version="2024-12-01-preview"
            )
            # Use deployment name if specified, otherwise use model name
            deployment_name = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')
            if deployment_name:
                self.model_name = deployment_name
            print("Using Azure OpenAI for RAG")
        else:
            # Use OpenAI directly
            openai_api_key = os.getenv('OPENAI_API_KEY')
            if not openai_api_key:
                raise ValueError("Either AZURE_OPENAI_API_KEY or OPENAI_API_KEY must be set")
            
            self.client = openai.OpenAI(api_key=openai_api_key)
            print("Using OpenAI directly for RAG")
    
    def generate_answer(self, question: str, relevant_chunks: List[Dict]) -> str:
        """Generate answer using RAG approach"""
        try:
            if not relevant_chunks:
                return "I couldn't find any relevant information to answer your question. Please try uploading some documents first."
            
            # Prepare context from relevant chunks
            context = self._prepare_context(relevant_chunks)
            
            # Create prompt for GPT-4
            prompt = self._create_prompt(question, context)
            
            # Generate response
            # For o4-mini model, don't use max_tokens or custom temperature
            if "o4" in self.model_name.lower():
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI research assistant. Answer questions based on the provided context from academic documents. Always cite your sources and be accurate in your responses."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
            else:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI research assistant. Answer questions based on the provided context from academic documents. Always cite your sources and be accurate in your responses."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    max_tokens=1000,
                    temperature=0.3
                )
            
            return response.choices[0].message.content
        
        except Exception as e:
            raise Exception(f"Error generating answer: {str(e)}")
    
    def _prepare_context(self, relevant_chunks: List[Dict]) -> str:
        """Prepare context from relevant chunks"""
        context_parts = []
        
        for i, chunk_info in enumerate(relevant_chunks, 1):
            chunk = chunk_info['chunk']
            metadata = chunk_info.get('metadata', {})
            
            # Format chunk with metadata
            source_info = f"Source {i}: "
            if metadata.get('title'):
                source_info += f"'{metadata['title']}'"
            if metadata.get('author'):
                source_info += f" by {metadata['author']}"
            
            context_parts.append(f"{source_info}\n{chunk}\n")
        
        return "\n".join(context_parts)
    
    def _create_prompt(self, question: str, context: str) -> str:
        """Create prompt for GPT-4"""
        prompt = f"""Based on the following context from academic documents, please answer the question below. 

Context:
{context}

Question: {question}

Please provide a comprehensive answer that:
1. Directly addresses the question
2. Uses information from the provided context
3. Cites specific sources when making claims
4. Acknowledges if the context doesn't fully answer the question
5. Maintains academic tone and accuracy

Answer:"""
        
        return prompt
    
    def generate_summary(self, chunks: List[Dict]) -> str:
        """Generate a summary of the document chunks"""
        try:
            if not chunks:
                return "No content available for summarization."
            
            # Prepare context
            context = self._prepare_context(chunks)
            
            # Create summary prompt
            summary_prompt = f"""Please provide a concise summary of the following academic content:

{context}

Summary:"""
            
            # For o4-mini model, don't use max_tokens or custom temperature
            if "o4" in self.model_name.lower():
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI research assistant. Provide clear, concise summaries of academic content."
                        },
                        {
                            "role": "user",
                            "content": summary_prompt
                        }
                    ]
                )
            else:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI research assistant. Provide clear, concise summaries of academic content."
                        },
                        {
                            "role": "user",
                            "content": summary_prompt
                        }
                    ],
                    max_tokens=500,
                    temperature=0.3
                )
            
            return response.choices[0].message.content
        
        except Exception as e:
            raise Exception(f"Error generating summary: {str(e)}")
    
    def generate_key_points(self, chunks: List[Dict]) -> List[str]:
        """Generate key points from document chunks"""
        try:
            if not chunks:
                return ["No content available for key points extraction."]
            
            # Prepare context
            context = self._prepare_context(chunks)
            
            # Create key points prompt
            key_points_prompt = f"""Extract the key points from the following academic content. Return them as a numbered list:

{context}

Key Points:"""
            
            # For o4-mini model, don't use max_tokens or custom temperature
            if "o4" in self.model_name.lower():
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI research assistant. Extract key points from academic content in a clear, numbered format."
                        },
                        {
                            "role": "user",
                            "content": key_points_prompt
                        }
                    ]
                )
            else:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI research assistant. Extract key points from academic content in a clear, numbered format."
                        },
                        {
                            "role": "user",
                            "content": key_points_prompt
                        }
                    ],
                    max_tokens=800,
                    temperature=0.3
                )
            
            # Parse response into list
            response_text = response.choices[0].message.content
            key_points = [point.strip() for point in response_text.split('\n') if point.strip()]
            
            return key_points
        
        except Exception as e:
            raise Exception(f"Error generating key points: {str(e)}")
    
    def answer_with_certainty(self, question: str, relevant_chunks: List[Dict]) -> Dict:
        """Generate answer with confidence level"""
        try:
            if not relevant_chunks:
                return {
                    "answer": "I couldn't find any relevant information to answer your question.",
                    "confidence": "low",
                    "reasoning": "No relevant documents found"
                }
            
            # Prepare context
            context = self._prepare_context(relevant_chunks)
            
            # Create prompt for confidence assessment
            prompt = f"""Based on the following context, answer the question and assess your confidence level.

Context:
{context}

Question: {question}

Please provide:
1. A comprehensive answer
2. Your confidence level (high/medium/low)
3. Reasoning for your confidence level

Format your response as:
Answer: [your answer]
Confidence: [high/medium/low]
Reasoning: [explanation]"""
            
            # For o4-mini model, don't use max_tokens or custom temperature
            if "o4" in self.model_name.lower():
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI research assistant. Provide accurate answers with confidence assessments."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )
            else:
                response = self.client.chat.completions.create(
                    model=self.model_name,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an AI research assistant. Provide accurate answers with confidence assessments."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    max_tokens=800,
                    temperature=0.3
                )
            
            response_text = response.choices[0].message.content
            
            # Parse response
            lines = response_text.split('\n')
            answer = ""
            confidence = "medium"
            reasoning = ""
            
            for line in lines:
                if line.startswith("Answer:"):
                    answer = line.replace("Answer:", "").strip()
                elif line.startswith("Confidence:"):
                    confidence = line.replace("Confidence:", "").strip().lower()
                elif line.startswith("Reasoning:"):
                    reasoning = line.replace("Reasoning:", "").strip()
            
            return {
                "answer": answer,
                "confidence": confidence,
                "reasoning": reasoning
            }
        
        except Exception as e:
            raise Exception(f"Error generating answer with certainty: {str(e)}") 