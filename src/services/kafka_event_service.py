"""
Kafka Event Service - Event publishing and subscription
"""
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Callable
from kafka import KafkaProducer, KafkaConsumer
from kafka.errors import KafkaError

from ..config import *
from ..models import get_session, OutboxEvent


class KafkaEventService:
    """Service for Kafka event publishing and subscription"""
    
    def __init__(self, bootstrap_servers: str, postgres_uri: str):
        self.bootstrap_servers = bootstrap_servers
        self.db_session = get_session(postgres_uri)
        
        # Create producer
        self.producer = KafkaProducer(
            bootstrap_servers=bootstrap_servers,
            value_serializer=lambda v: json.dumps(v).encode('utf-8'),
            key_serializer=lambda k: k.encode('utf-8') if k else None
        )
    
    def publish_event(
        self,
        topic: str,
        event_type: str,
        event_data: Dict,
        key: str = None
    ) -> bool:
        """
        Publish event to Kafka
        
        Args:
            topic: Kafka topic
            event_type: Event type
            event_data: Event data
            key: Event key
        
        Returns:
            success: Whether publishing succeeded
        """
        try:
            # Create event message
            event_message = {
                "event_id": str(uuid.uuid4()),
                "event_type": event_type,
                "timestamp": datetime.utcnow().isoformat(),
                "data": event_data
            }
            
            # Publish to Kafka
            future = self.producer.send(
                topic,
                value=event_message,
                key=key
            )
            
            # Wait for confirmation
            result = future.get(timeout=10)
            
            return True
            
        except KafkaError as e:
            print(f"Failed to publish event: {e}")
            return False
    
    def publish_outbox_events(self) -> int:
        """
        Publish pending events from outbox
        
        Returns:
            count: Number of events published
        """
        # Get pending events
        pending_events = self.db_session.query(OutboxEvent).filter_by(status="pending").all()
        
        published_count = 0
        for event in pending_events:
            # Publish to Kafka
            topic = f"{KAFKA_TOPIC_PREFIX}{event.event_type}"
            success = self.publish_event(
                topic,
                event.event_type,
                event.payload,
                event.aggregate_id
            )
            
            if success:
                # Update event status
                event.status = "published"
                event.published_at = datetime.utcnow()
                self.db_session.commit()
                published_count += 1
        
        return published_count
    
    def subscribe_to_events(
        self,
        topics: List[str],
        group_id: str,
        handler: Callable[[Dict], None]
    ) -> KafkaConsumer:
        """
        Subscribe to Kafka events
        
        Args:
            topics: List of topics to subscribe
            group_id: Consumer group ID
            handler: Event handler function
        
        Returns:
            consumer: Kafka consumer
        """
        consumer = KafkaConsumer(
            *topics,
            bootstrap_servers=self.bootstrap_servers,
            group_id=group_id,
            value_deserializer=lambda m: json.loads(m.decode('utf-8')),
            key_deserializer=lambda m: m.decode('utf-8') if m else None,
            auto_offset_reset='latest',
            enable_auto_commit=True
        )
        
        return consumer
    
    def consume_events(
        self,
        consumer: KafkaConsumer,
        handler: Callable[[Dict], None],
        timeout_ms: int = 1000
    ):
        """
        Consume events from Kafka
        
        Args:
            consumer: Kafka consumer
            handler: Event handler function
            timeout_ms: Poll timeout in milliseconds
        """
        for message in consumer:
            try:
                event_data = message.value
                handler(event_data)
            except Exception as e:
                print(f"Failed to handle event: {e}")
    
    def close(self):
        """Close Kafka producer"""
        self.producer.close()


class EventHandler:
    """Handler for different event types"""
    
    def __init__(self, lance_db_uri: str, postgres_uri: str):
        self.lance_db_uri = lance_db_uri
        self.postgres_uri = postgres_uri
    
    def handle_clip_normalized(self, event_data: Dict):
        """Handle clip normalized event"""
        # Trigger embedding generation
        print(f"Handling clip normalized event: {event_data}")
    
    def handle_embedding_generated(self, event_data: Dict):
        """Handle embedding generated event"""
        # Update embedding status
        print(f"Handling embedding generated event: {event_data}")
    
    def handle_case_created(self, event_data: Dict):
        """Handle case created event"""
        # Trigger case mining
        print(f"Handling case created event: {event_data}")
    
    def handle_dataset_version_created(self, event_data: Dict):
        """Handle dataset version created event"""
        # Trigger dataset validation
        print(f"Handling dataset version created event: {event_data}")


def create_kafka_event_service(
    bootstrap_servers: str = None,
    postgres_uri: str = None
) -> KafkaEventService:
    """Create Kafka event service instance"""
    bootstrap_servers = bootstrap_servers or KAFKA_BOOTSTRAP_SERVERS
    postgres_uri = postgres_uri or POSTGRES_URI
    return KafkaEventService(bootstrap_servers, postgres_uri)


def start_event_consumer(
    kafka_service: KafkaEventService,
    topics: List[str],
    group_id: str,
    handler: EventHandler
):
    """Start event consumer"""
    consumer = kafka_service.subscribe_to_events(topics, group_id, lambda e: None)
    
    # Define event routing
    def route_event(event_data: Dict):
        event_type = event_data.get("event_type")
        
        if event_type == "clip_normalized":
            handler.handle_clip_normalized(event_data)
        elif event_type == "embedding_generated":
            handler.handle_embedding_generated(event_data)
        elif event_type == "case_created":
            handler.handle_case_created(event_data)
        elif event_type == "dataset_version_created":
            handler.handle_dataset_version_created(event_data)
    
    # Start consuming
    kafka_service.consume_events(consumer, route_event)