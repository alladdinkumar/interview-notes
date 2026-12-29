# check: syntax   (needs Docker, confluent-kafka and testcontainers)
import json
import time
import uuid

import pytest
from confluent_kafka import Consumer, Producer
from testcontainers.kafka import KafkaContainer


@pytest.fixture(scope="session")
def broker():
    with KafkaContainer() as kafka:
        yield kafka.get_bootstrap_server()


def wait_for(consumer, wanted, seconds=15):
    """Reads until the event with this ID appears. No sleep, but a limit."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        message = consumer.poll(0.5)
        if message is None:
            continue
        if message.error():
            raise RuntimeError(message.error())
        event = json.loads(message.value())
        if event["id"] == wanted:
            return message.key().decode(), event
    raise AssertionError(f"event {wanted} did not arrive within {seconds} s")


def test_an_order_event_arrives_with_its_key(broker):
    order = str(uuid.uuid4())                               # unique: old messages do no harm
    producer = Producer({"bootstrap.servers": broker, "acks": "all", "enable.idempotence": True})
    producer.produce("orders", key="user7", value=json.dumps({"id": order, "amount": 10}))
    assert producer.flush(10) == 0                          # 0: nothing left unsent

    consumer = Consumer({"bootstrap.servers": broker, "group.id": f"test-{order}",
                         "auto.offset.reset": "earliest"})
    consumer.subscribe(["orders"])
    try:
        key, event = wait_for(consumer, order)
        assert key == "user7" and event["amount"] == 10
    finally:
        consumer.close()
