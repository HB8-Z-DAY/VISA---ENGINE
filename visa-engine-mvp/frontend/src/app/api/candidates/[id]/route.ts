/**
 * GET /api/candidates/[id]
 * Get a single candidate with full session details
 *
 * PATCH /api/candidates/[id]
 * Update candidate (notes, internal metadata)
 *
 * DELETE /api/candidates/[id]
 * Soft delete a candidate
 */

import { createClient } from '@/lib/supabase/server'
import { NextResponse } from 'next/server'

export async function GET(
  request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params
    const supabase = await createClient()

    // Get current user
    const {
      data: { user },
    } = await supabase.auth.getUser()

    if (!user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
    }

    // Fetch candidate with full session data
    const { data: candidate, error } = await supabase
      .from('candidates')
      .select(
        `
        *,
        session:sessions(*)
      `
      )
      .eq('id', id)
      .eq('employer_id', user.id)
      .is('deleted_at', null)
      .single()

    if (error || !candidate) {
      return NextResponse.json(
        { error: 'Candidate not found' },
        { status: 404 }
      )
    }

    return NextResponse.json({ candidate })
  } catch (error) {
    console.error('Get candidate error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}

export async function PATCH(
  request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params
    const supabase = await createClient()

    // Get current user
    const {
      data: { user },
    } = await supabase.auth.getUser()

    if (!user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
    }

    const body = await request.json()
    const { notes, internal_metadata } = body

    // Verify ownership
    const { data: existing } = await supabase
      .from('candidates')
      .select('id')
      .eq('id', id)
      .eq('employer_id', user.id)
      .is('deleted_at', null)
      .single()

    if (!existing) {
      return NextResponse.json(
        { error: 'Candidate not found' },
        { status: 404 }
      )
    }

    // Update candidate
    const updateData: any = {}
    if (notes !== undefined) updateData.notes = notes
    if (internal_metadata !== undefined)
      updateData.internal_metadata = internal_metadata

    const { data: candidate, error } = await supabase
      .from('candidates')
      .update(updateData)
      .eq('id', id)
      .select()
      .single()

    if (error) {
      console.error('Error updating candidate:', error)
      return NextResponse.json(
        { error: 'Failed to update candidate' },
        { status: 500 }
      )
    }

    return NextResponse.json({
      message: 'Candidate updated successfully',
      candidate,
    })
  } catch (error) {
    console.error('Update candidate error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}

export async function DELETE(
  request: Request,
  { params }: { params: Promise<{ id: string }> }
) {
  try {
    const { id } = await params
    const supabase = await createClient()

    // Get current user
    const {
      data: { user },
    } = await supabase.auth.getUser()

    if (!user) {
      return NextResponse.json({ error: 'Unauthorized' }, { status: 401 })
    }

    // Verify ownership
    const { data: existing } = await supabase
      .from('candidates')
      .select('id')
      .eq('id', id)
      .eq('employer_id', user.id)
      .is('deleted_at', null)
      .single()

    if (!existing) {
      return NextResponse.json(
        { error: 'Candidate not found' },
        { status: 404 }
      )
    }

    // Soft delete
    const { error } = await supabase
      .from('candidates')
      .update({ deleted_at: new Date().toISOString() })
      .eq('id', id)

    if (error) {
      console.error('Error deleting candidate:', error)
      return NextResponse.json(
        { error: 'Failed to delete candidate' },
        { status: 500 }
      )
    }

    return NextResponse.json({ message: 'Candidate deleted successfully' })
  } catch (error) {
    console.error('Delete candidate error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}
