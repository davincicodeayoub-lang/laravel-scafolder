@extends('layouts.app')

@section('title', 'blogs')

@section('content')
<div class="container py-4">
    <div class="d-flex justify-content-between align-items-center mb-3">
        <h1>blogs</h1>
        <a href="{{ route('blogs.create') }}" class="btn btn-primary">Add New</a>
    </div>

    @if(session('success'))
        <div class="alert alert-success">{{ session('success') }}</div>
    @endif

    <div class="card">
        <div class="card-body p-0">
            @if($blogs->isEmpty())
                <p class="text-center py-4 text-muted">No blogs found.</p>
            @else
                <table class="table mb-0">
                    <thead>
                        <tr>
                            <th>ID</th>
                            <th>Title</th>
                            <th>Actions</th>
                        </tr>
                    </thead>
                    <tbody>
                        @foreach($blogs as $blog)
                        <tr>
                            <td>{{ $blog->id }}</td>
                            <td>{{ $blog->title }}</td>
                            <td>
                                <a href="{{ route('blogs.show', $blog) }}" class="btn btn-sm btn-outline-info">View</a>
                                <a href="{{ route('blogs.edit', $blog) }}" class="btn btn-sm btn-outline-warning">Edit</a>
                                <form action="{{ route('blogs.destroy', $blog) }}" method="POST" style="display:inline;">
                                    @csrf @method('DELETE')
                                    <button type="submit" class="btn btn-sm btn-outline-danger"
                                            onclick="return confirm('Delete this?')">Delete</button>
                                </form>
                            </td>
                        </tr>
                        @endforeach
                    </tbody>
                </table>
            @endif
        </div>
    </div>
</div>
@endsection