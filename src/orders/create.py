def create_order(req, store):
    key = req.headers.get('Idempotency-Key')
    if not key:
        raise ValueError('Idempotency-Key required')
    if key in store:
        return store[key]
    order = {'id': req.body['id'], 'items': req.body['items']}
    store[key] = order
    return order
